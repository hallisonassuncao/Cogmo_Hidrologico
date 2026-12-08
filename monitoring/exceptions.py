from rest_framework.views import exception_handler

DISCLAIMER = (
    "Dados simulados para fins didáticos. Não representam rios reais e não devem "
    "embasar alertas ou decisões."
)


def api_exception_handler(exc, context):
    """Padroniza erros: {simulated, disclaimer, error:{status, code, message, details}}."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    if isinstance(data, dict) and "detail" in data:
        message, details = str(data["detail"]), None
    else:
        message, details = "Parâmetros inválidos.", data

    response.data = {
        "simulated": True,
        "disclaimer": DISCLAIMER,
        "error": {
            "status": response.status_code,
            "code": getattr(exc, "default_code", "error"),
            "message": message,
            "details": details,
        },
    }
    return response
