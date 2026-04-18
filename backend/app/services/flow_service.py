from sqlalchemy.orm import Session


class FlowService:
    def __init__(self, db: Session) -> None:
        self.db = db

