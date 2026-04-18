from app.schemas.common import IDSchema, ORMModel


class ProjectCreate(ORMModel):
    name: str
    root_path: str
    package_name: str | None = None
    app_id: str | None = None
    notes: str | None = None


class ProjectRead(IDSchema):
    name: str
    root_path: str
    package_name: str | None = None
    app_id: str | None = None
    status: str
    notes: str | None = None


class ProjectUpdate(ORMModel):
    name: str | None = None
    package_name: str | None = None
    app_id: str | None = None
    status: str | None = None
    notes: str | None = None
