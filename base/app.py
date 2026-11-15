from fastapi import FastAPI , Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse


app=FastAPI()


templates= Jinja2Templates(directory='temp')

app.mount('/static',StaticFiles(directory='static'),name='static')

# Temporary storage for learning
watches = [
    {
        "name": "Chronos Minimalist Black",
        "category": "Automatic",
        "price": 2450,
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30"
    }
]


@app.get('/')
def home(request:Request):
    return templates.TemplateResponse(
        request=request,
        name='home.html',
        context={
            'name':"Rihan",
            "sale":"Flat 10% discount"
        }
    )


@app.get('/admin')
def admin(request:Request):
    return templates.TemplateResponse(
        request=request,
        name='admin.html',
        context={}
    )

@app.post("/admin/watches")
def add_watch(
      name: str = Form(...),
    category: str = Form(...),
    price: float = Form(...),
    image: str = Form(...)  

):
    new_watch={
        'name':name,
        'category':category,
        'price':price,
        'image': image
    }
    watches.append(new_watch)

    return RedirectResponse(
        url='/',
        status_code=303
    )
      
 

