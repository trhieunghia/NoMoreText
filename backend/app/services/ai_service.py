from sqlalchemy.orm import Session


class AIService:
    def __init__(self, db: Session) -> None:
        self.db = db

