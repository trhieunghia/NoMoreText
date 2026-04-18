from sqlalchemy.orm import Session


class RunService:
    def __init__(self, db: Session) -> None:
        self.db = db

