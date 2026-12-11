from fastapi import FastAPI
from src.backend.model import *
from src.backend.crud import *
from . import smtp
from fastapi.middleware.cors import CORSMiddleware
import os
from contextlib import asynccontextmanager
from src.backend.crud import init_unvertified_email

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_unvertified_email()
    yield

app = FastAPI(lifespan=lifespan)

origins = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS",
        "https://ccucarpool.me,https://www.ccucarpool.me",
    ).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/apitest")
def apitest():
    return {"all":"good"}

@app.post("/vertify/email")
def vertify_email(req: EmailVertification):
    if email_exist(req.email):
        return {"exist": True}
    smtp.send_vertification_code(req.email)
    return {"exist": False}

@app.post("/vertify/code")
def vertify_code(req: CodeVertification):
    email_ver_code = get_vertification_code(req.user.email)
    print("ver_code:", email_ver_code)
    if (req.code == email_ver_code and email_ver_code != 0):
        retUser = create_user(req.user)
        change_vertification_code(req.user.email)
        return {"status": True,
                "user": retUser}
    else:
        return {"status": False,
                "user": None}

@app.post("/login")
def login(req: LoginFormat):
    # print("pwd in db:", check_password(req))
    # print("input pwd:", req.password)
    if check_password(req) == req.password:
        thisUser = get_user(req)
        return {"login": True,
                "user": thisUser}
    return {"login": False}

@app.post("/carpool/post")
def carpool_post(req: CarpoolPost):
    try:
        create_post(req)
        smtp.send_post_successful_message(req)
        return {"success": True}
    except Exception:
        return {"success": False}

@app.post("/carpool/filter")
def carpool_filter(req: CarpoolFilter):
    return {"posts": search_post(req)}

@app.post("/carpool/join")
def carpool_join(req: CarpoolJoin):
    join_user(req)
    return {"success": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host= "0.0.0.0", port= 8000)