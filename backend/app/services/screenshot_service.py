from sqlalchemy.orm import Session


class ScreenshotService:
    def __init__(self, db: Session) -> None:
        self.db = db

