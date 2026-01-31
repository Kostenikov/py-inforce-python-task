from django.utils.deprecation import MiddlewareMixin

BUILD_TO_VERSION = {
    100: "1.0",
    110: "1.1",
    200: "2.0",
}


def map_build_to_version(build):
    if build is None:
        return None
    return BUILD_TO_VERSION.get(build, None)


class ClientBuildMiddleware(MiddlewareMixin):
    def process_request(self, request):
        header = request.META.get("HTTP_X_APP_BUILD")
        try:
            request.client_build = int(header) if header else None
        except (TypeError, ValueError):
            request.client_build = None
        request.client_version = map_build_to_version(request.client_build)
