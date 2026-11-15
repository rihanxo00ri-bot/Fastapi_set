from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


app=FastAPI()

#mount static dict
app.mount('/static',StaticFiles(directory='static'),name='static')

#config the html dict

templates=Jinja2Templates(directory='temp')


#home page
@app.get('/')
async def home(request:Request):
    return templates.TemplateResponse(
        request=request,
        name='home.html',
        context={

        }
    )

@app.get('/about')
async def about(request:Request):
    return templates.TemplateResponse(
        request=request,
        name='about.html',
        context={}
    )
         
    