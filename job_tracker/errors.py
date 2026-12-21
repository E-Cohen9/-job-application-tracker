from flask import jsonify


def error_response(code: str, message: str, status: int):
    return jsonify({
        "code": code,
        "message": message
    }), status


def register_error_handlers(app):
    @app.errorhandler(404)
    def handle_not_found(error):
        return error_response(
            "NOT_FOUND",
            "Resource not found.",
            404
        )

    @app.errorhandler(400)
    def handle_bad_request(error):
        return error_response(
            "BAD_REQUEST",
            "The request could not be processed.",
            400
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        response, status = error_response(
            "METHOD_NOT_ALLOWED",
            "This HTTP method is not allowed for this resource.",
            405
        )
        response.headers["Allow"] = ", ".join(error.valid_methods or [])
        return response, status

    @app.errorhandler(500)
    def handle_internal_server_error(error):
        return error_response(
            "INTERNAL_SERVER_ERROR",
            "An unexpected server error occurred.",
            500
        )