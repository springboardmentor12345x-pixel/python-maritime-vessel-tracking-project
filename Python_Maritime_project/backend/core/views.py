import json
import jwt
import datetime
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings
from .models import Vessel
from django.forms.models import model_to_dict

# Simple helper to decode Authorization header token
def get_user_from_request(request):
    auth = request.headers.get("Authorization") or request.META.get("HTTP_AUTHORIZATION")
    if not auth:
        return None, JsonResponse({"msg": "Authorization header required"}, status=401)
    parts = auth.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None, JsonResponse({"msg": "Authorization header must be: Bearer <token>"}, status=401)
    token = parts[1]
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        username = payload.get("username")
        user = User.objects.filter(username=username).first()
        if not user:
            return None, JsonResponse({"msg": "User not found"}, status=401)
        # optionally: check expiry contained in payload (jwt.decode raises if expired)
        return user, None
    except jwt.ExpiredSignatureError:
        return None, JsonResponse({"msg": "token expired"}, status=401)
    except Exception as e:
        return None, JsonResponse({"msg": "invalid token", "err": str(e)}, status=401)

def index(request):
    return JsonResponse({"msg": "Django simple maritime API. Endpoints: /api/register, /api/login, /api/vessels"})

@csrf_exempt
def register_view(request):
    if request.method != "POST":
        return JsonResponse({"msg": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"msg": "invalid json"}, status=400)
    username = data.get("username")
    password = data.get("password")
    email = data.get("email", "")
    if not username or not password:
        return JsonResponse({"msg": "username and password required"}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({"msg": "username exists"}, status=400)
    user = User(username=username, email=email)
    user.password = make_password(password)
    user.save()
    return JsonResponse({"msg": "user created"}, status=201)

@csrf_exempt
def login_view(request):
    if request.method != "POST":
        return JsonResponse({"msg": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
    except:
        return JsonResponse({"msg": "invalid json"}, status=400)
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return JsonResponse({"msg": "username and password required"}, status=400)
    user = User.objects.filter(username=username).first()
    if not user or not check_password(password, user.password):
        return JsonResponse({"msg": "invalid credentials"}, status=401)
    payload = {
        "username": user.username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=settings.JWT_EXP_SECONDS)
    }
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    # PyJWT returns string in v2; ensure str
    if isinstance(token, bytes):
        token = token.decode("utf-8")
    return JsonResponse({"access_token": token, "username": user.username})

def profile_view(request):
    user, err = get_user_from_request(request)
    if err:
        return err
    return JsonResponse({"username": user.username, "email": user.email})

@csrf_exempt
def vessels_view(request):
    # GET -> list vessels, POST -> add vessel (protected)
    if request.method == "GET":
        user, err = get_user_from_request(request)
        if err:
            return err
        vessels = Vessel.objects.all()
        out = [model_to_dict(v) for v in vessels]
        return JsonResponse(out, safe=False)
    elif request.method == "POST":
        user, err = get_user_from_request(request)
        if err:
            return err
        try:
            data = json.loads(request.body)
        except:
            return JsonResponse({"msg": "invalid json"}, status=400)
        imo = data.get("imo")
        name = data.get("name")
        last_lat = data.get("last_lat")
        last_lon = data.get("last_lon")
        last_reported = data.get("last_reported")
        if not imo or not name:
            return JsonResponse({"msg": "imo and name are required"}, status=400)
        if Vessel.objects.filter(imo=imo).exists():
            return JsonResponse({"msg": "vessel with IMO exists"}, status=400)
        v = Vessel(imo=imo, name=name, last_lat=last_lat, last_lon=last_lon, last_reported=last_reported)
        v.save()
        return JsonResponse({"msg": "vessel created", "id": v.id}, status=201)
    else:
        return JsonResponse({"msg": "method not allowed"}, status=405)
