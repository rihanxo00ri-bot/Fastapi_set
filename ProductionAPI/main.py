from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import logging

app = FastAPI()

logger = logging.getLogger(__name__)

products = {
    1: {
        "name": "Laptop",
        "price": 50000
    },
    2: {
        "name": "Mouse",
        "price": 500
    }
}

class AppException(Exception):

    def __init__(self, status_code:int, error_code:str,message:str):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message

        super().__init__(message)


@app.exception_handler(AppException)
async def handle_app_exception(
    request: Request,
    exc: AppException
):
    logger.exception(
        "Unexcpected error ocuured"
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.error_code,
                "message": exc.message
            }
        }
    )

@app.get("/products/{product_id}")
async def get_product(product_id: int):

    product = products.get(product_id)

    if product is None:

        raise AppException(
            status_code=404,
            error_code="PRODUCT_NOT_FOUND",
            message="The requested product does not exist"
        )

    return product