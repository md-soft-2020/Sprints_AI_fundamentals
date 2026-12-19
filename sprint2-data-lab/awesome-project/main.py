from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message: Hello world!"}

"""
dynamic endpoint with a parameter "item_id
Here the url inside the get() depends on the value of the parameter item_id
"""
@app.get("item/{item_id}")
def read_item(item_id: int):
    return {"item_id": item_id}