import os
from uuid import uuid4
from sqlalchemy import select
from werkzeug.utils import secure_filename
from app.extensions import db
from app.features.expense.models import ExpenseImage

class FileService:
    ALLOWED_EXTENSIONS = [".png", ".jpg", ".jpeg", ".webp"]

    @staticmethod
    def upload_file(file, expense_id):
        """Uploads a file associated with a specific expense.

        Args:
            file: The file object to be uploaded.
            expense_id: The ID of the expense to associate the file with.
        Raises:
            ValueError: If the file is invalid or has an unsupported type.
            RuntimeError: If there is an error during database operations.
        Returns:
            ExpenseImage: The stored ExpenseImage object.
        """
        if not file or not file.filename:
            raise ValueError("Invalid file provided")

        unique_filename = uuid4()
        _, ext = os.path.splitext(secure_filename(file.filename))

        if ext.lower() not in FileService.ALLOWED_EXTENSIONS:
            raise ValueError("Invalid file type")

        try:
            image = ExpenseImage(
                expense_id=expense_id,
                name=str(unique_filename),
                mime_type=file.content_type,
                data=file.read()
            )

            db.session.add(image)
            db.session.commit()

            print(unique_filename)

            return image

        except Exception as e:
            db.session.rollback()
            raise RuntimeError(f"Failed to store image in DB: {e}")

    @staticmethod
    def get_file(name: str) -> (ExpenseImage | None):
        """Retrieves a file by its name.
        
        Args:
            name (str): The name of the file to retrieve.
        Returns:
            ExpenseImage | None: The ExpenseImage object if found, otherwise None.
        """
        file = db.session.execute(select(ExpenseImage).filter_by(name=name)).scalar_one_or_none()
        return file