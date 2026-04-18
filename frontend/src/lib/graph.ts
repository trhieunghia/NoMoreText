import type { Edge, Screen } from '../api/types';

export type RouteStep = {
  screenId: string;
  screenName: string;
  action?: string;
  edgeId?: string;
};

export type GraphFacets = {
  modules: string[];
  types: string[];
  tags: string[];
};

function readMetadataTags(screen: Screen): string[] {
  if (!screen.metadata_json) return [];

  try {
    const parsed = JSON.parse(screen.metadata_json) as { tags?: unknown };
    if (!Array.isArray(parsed.tags)) return [];
    return parsed.tags.filter((item): item is string => typeof item === 'string' && item.trim().length > 0);
  } catch {
    return [];
  }
}

export function deriveScreenTags(screen: Screen): string[] {
  const tags = new Set<string>(readMetadataTags(screen));

  if (screen.is_launcher) tags.add('launcher');
  if (screen.entry_point) tags.add('entry-point');
  if (screen.layout_path) tags.add('layout-bound');
  if (screen.navigation_graph_path) tags.add('navigation-graph');
  if (screen.has_screenshot) tags.add('has-screenshot');
  if (screen.layout_path?.includes('.xml')) tags.add('xml-layout');
  if (screen.file_path.toLowerCase().includes('compose')) tags.add('compose');

  return [...tags].sort((left, right) => left.localeCompare(right));
}

export function collectGraphFacets(screens: Screen[]): GraphFacets {
  const modules = new Set<string>();
  const types = new Set<string>();
  const tags = new Set<string>();

  for (const screen of screens) {
    if (screen.module_name?.trim()) {
      modules.add(screen.module_name.trim());
    }

    if (screen.type?.trim()) {
      types.add(screen.type.trim());
    }

    for (const tag of deriveScreenTags(screen)) {
      tags.add(tag);
    }
  }

  return {
    modules: [...modules].sort((left, right) => left.localeCompare(right)),
    types: [...types].sort((left, right) => left.localeCompare(right)),
    tags: [...tags].sort((left, right) => left.localeCompare(right)),
  };
}

export function findPath(nodes: Screen[], edges: Edge[], fromId: string, toId: string): RouteStep[] {
  if (!fromId || !toId) return [];
  if (fromId === toId) {
    const node = nodes.find((item) => item.id === fromId);
    return node ? [{ screenId: node.id, screenName: node.name }] : [];
  }

  const adjacency = new Map<string, Edge[]>();
  for (const edge of edges) {
    if (!edge.to_screen_id) continue;
    const list = adjacency.get(edge.from_screen_id) ?? [];
    list.push(edge);
    adjacency.set(edge.from_screen_id, list);
  }

  const queue: string[] = [fromId];
  const visited = new Set<string>([fromId]);
  const prev = new Map<string, { node: string; edge: Edge }>();

  while (queue.length > 0) {
    const current = queue.shift()!;
    for (const edge of adjacency.get(current) ?? []) {
      const next = edge.to_screen_id!;
      if (visited.has(next)) continue;
      visited.add(next);
      prev.set(next, { node: current, edge });
      if (next === toId) {
        queue.length = 0;
        break;
      }
      queue.push(next);
    }
  }

  if (!prev.has(toId)) return [];

  const path: RouteStep[] = [];
  let cursor = toId;
  while (cursor !== fromId) {
    const current = prev.get(cursor);
    if (!current) break;
    const node = nodes.find((item) => item.id === cursor);
    path.push({
      screenId: cursor,
      screenName: node?.name ?? cursor,
      action: current.edge.trigger_type,
      edgeId: current.edge.id,
    });
    cursor = current.node;
  }

  const start = nodes.find((item) => item.id === fromId);
  if (start) {
    path.push({ screenId: start.id, screenName: start.name });
  }

  return path.reverse();
}

export function buildYamlPreview(route: RouteStep[]): string {
  if (route.length === 0) return '# No route available';
  return [
    'appId: com.example.app',
    '---',
    ...route.flatMap((step, index) => {
      if (index === 0) {
        return [`- launchApp`, `- assertVisible: "${step.screenName}"`];
      }
      return [
        `- # Move to ${step.screenName}`,
        `- tapOn: "${step.screenName}"`,
        `- takeScreenshot: "${step.screenName}"`,
      ];
    }),
  ].join('\n');
}

export type GraphLayoutNode = {
  screen: Screen;
  x: number;
  y: number;
  width: number;
  height: number;
  level: number;
};

export type GraphLayoutEdge = {
  edge: Edge;
  from: GraphLayoutNode;
  to: GraphLayoutNode | null;
  highlighted: boolean;
  d: string;
};

export type GraphLayout = {
  nodes: GraphLayoutNode[];
  edges: GraphLayoutEdge[];
  width: number;
  height: number;
};

export function buildGraphLayout(
  screens: Screen[],
  edges: Edge[],
  options?: {
    activeScreenId?: string;
    highlightedEdgeIds?: string[];
    highlightedScreenIds?: string[];
  },
): GraphLayout {
  const nodeWidth = 220;
  const nodeHeight = 88;
  const xGap = 60;
  const yGap = 28;
  const leftPadding = 40;
  const topPadding = 40;

  const adjacency = new Map<string, Edge[]>();
  const incomingCount = new Map<string, number>();

  for (const edge of edges) {
    if (!edge.to_screen_id) continue;
    const list = adjacency.get(edge.from_screen_id) ?? [];
    list.push(edge);
    adjacency.set(edge.from_screen_id, list);
    incomingCount.set(edge.to_screen_id, (incomingCount.get(edge.to_screen_id) ?? 0) + 1);
  }

  const roots = screens.filter((screen) => screen.entry_point || screen.is_launcher || !(incomingCount.get(screen.id) ?? 0));
  const levels = new Map<string, number>();
  const queue: string[] = [];

  for (const root of roots) {
    levels.set(root.id, 0);
    queue.push(root.id);
  }

  if (queue.length === 0 && screens.length > 0) {
    levels.set(screens[0].id, 0);
    queue.push(screens[0].id);
  }

  while (queue.length > 0) {
    const current = queue.shift()!;
    const currentLevel = levels.get(current) ?? 0;
    for (const edge of adjacency.get(current) ?? []) {
      if (!edge.to_screen_id) continue;
      const next = edge.to_screen_id;
      const nextLevel = currentLevel + 1;
      const existing = levels.get(next);
      if (existing === undefined || nextLevel < existing) {
        levels.set(next, nextLevel);
        queue.push(next);
      }
    }
  }

  const buckets = new Map<number, Screen[]>();
  for (const screen of screens) {
    const level = levels.get(screen.id) ?? 0;
    const list = buckets.get(level) ?? [];
    list.push(screen);
    buckets.set(level, list);
  }

  const layoutNodes: GraphLayoutNode[] = [];
  let maxHeight = 0;
  const sortedLevels = [...buckets.keys()].sort((a, b) => a - b);

  for (const level of sortedLevels) {
    const bucket = buckets.get(level) ?? [];
    const columnX = leftPadding + level * (nodeWidth + xGap);

    bucket.forEach((screen, index) => {
      const x = columnX;
      const y = topPadding + index * (nodeHeight + yGap);
      layoutNodes.push({
        screen,
        x,
        y,
        width: nodeWidth,
        height: nodeHeight,
        level,
      });
      maxHeight = Math.max(maxHeight, y + nodeHeight);
    });
  }

  const nodeById = new Map(layoutNodes.map((node) => [node.screen.id, node]));
  const highlightedEdgeIds = new Set(options?.highlightedEdgeIds ?? []);
  const highlightedScreenIds = new Set(options?.highlightedScreenIds ?? []);
  if (options?.activeScreenId) {
    highlightedScreenIds.add(options.activeScreenId);
  }

  const layoutEdges: GraphLayoutEdge[] = [];
  for (const edge of edges) {
    if (!edge.to_screen_id) continue;
    const from = nodeById.get(edge.from_screen_id);
    const to = nodeById.get(edge.to_screen_id);
    if (!from || !to) continue;
    const highlighted = highlightedEdgeIds.has(edge.id) || highlightedScreenIds.has(from.screen.id) || highlightedScreenIds.has(to.screen.id);
    const d = buildEdgePath(from, to);
    layoutEdges.push({ edge, from, to, highlighted, d });
  }

  const width = layoutNodes.reduce((acc, node) => Math.max(acc, node.x + node.width), 0) + leftPadding;
  const height = Math.max(maxHeight + topPadding, 280);

  return { nodes: layoutNodes, edges: layoutEdges, width, height };
}

function buildEdgePath(from: GraphLayoutNode, to: GraphLayoutNode): string {
  const startX = from.x + from.width;
  const startY = from.y + from.height / 2;
  const endX = to.x;
  const endY = to.y + to.height / 2;
  const midX = startX + (endX - startX) * 0.5;
  return `M ${startX} ${startY} C ${midX} ${startY}, ${midX} ${endY}, ${endX} ${endY}`;
}
