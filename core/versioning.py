CAPABILITIES = {
    "1.0": {
        "results_format": "flat",
        "vote_response": "minimal",
    },
    "1.1": {
        "results_format": "flat",
        "vote_response": "minimal",
    },
    "2.0": {
        "results_format": "with_winners",
        "vote_response": "detailed",
    },
}

DEFAULT_VERSION = "1.0"


def get_capabilities(request):
    client_version = getattr(request, "client_version", None) or DEFAULT_VERSION
    return CAPABILITIES.get(client_version, CAPABILITIES[DEFAULT_VERSION])
