
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
import uuid

app = FastAPI()

UPLOAD_DIR = Path("private_uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024


@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...)
):
    # 1. Validate extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # 2. Validate MIME type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Invalid content type"
        )

    # 3. Generate server-side filename
    safe_filename = f"{uuid.uuid4()}.pdf"
    file_path = UPLOAD_DIR / safe_filename

    total_size = 0
    first_chunk = True

    try:
        with file_path.open("xb") as buffer:

            while chunk := await file.read(1024 * 1024):

                # 4. Check file signature
                if first_chunk:
                    if not chunk.startswith(b"%PDF-"):
                        raise HTTPException(
                            status_code=400,
                            detail="Invalid PDF content"
                        )
                    first_chunk = False

                # 5. Check file size
                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds 5 MB limit"
                    )

                # 6. Save the chunk
                buffer.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty file is not allowed"
            )

        return {
            "message": "Resume uploaded successfully",
            "filename": safe_filename,
            "size": total_size
        }

    except Exception:
        # Delete incomplete or rejected files
        file_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()
