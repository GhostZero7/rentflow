from graphene_django.views import GraphQLView
from rest_framework_simplejwt.authentication import JWTAuthentication


class AuthenticatedGraphQLView(GraphQLView):
    jwt_authentication = JWTAuthentication()

    def dispatch(self, request, *args, **kwargs):
        if not getattr(request, 'user', None) or not request.user.is_authenticated:
            try:
                user_auth_tuple = self.jwt_authentication.authenticate(request)
            except Exception:
                user_auth_tuple = None
            if user_auth_tuple is not None:
                request.user, request.auth = user_auth_tuple
        return super().dispatch(request, *args, **kwargs)
