from sqlalchemy.orm import Session


class GraphService:
    def __init__(self, db: Session) -> None:
        self.db = db

