import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')

import base64
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
from threading import Lock

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import UnidentifiedImageError

from test import Test

ROOT = Path(__file__).resolve().parent
model_lock = Lock()


@asynccontextmanager
async def lifespan(app):
    app.state.lab = Test()
    yield


app = FastAPI(lifespan=lifespan)
app.mount('/images', StaticFiles(directory=ROOT / 'demo_data' / 'images'), name='images')


@app.get('/')
def index():
    return FileResponse(ROOT / 'web' / 'index.html')


def build_response(lab, scores):
    order = lab.model.rank(scores)
    results = []
    for index in order[:5]:
        row = lab.gallery[int(index)]
        results.append({
            'row': int(index) + 1,
            'image': '/images/' + Path(row['image']).name,
            'caption': row['caption'],
            'headline': row['headline'],
            'score': float(scores[index]),
        })

    fig, ax = plt.subplots(figsize=(8, 3.4), layout='constrained')
    colors = ['#3c6e96' if i == int(order[0]) else '#a4bdd0' for i in range(len(scores))]
    ax.bar(range(1, len(scores) + 1), scores, color=colors)
    ax.set(xlabel='Gallery row', ylabel='Cosine similarity', title='Similarity by gallery row')
    ax.set_xticks(range(1, len(scores) + 1))
    ax.axhline(0, color='#687780', linewidth=0.7)
    output = BytesIO()
    fig.savefig(output, format='png', dpi=140)
    plt.close(fig)
    return {'results': results, 'chart': base64.b64encode(output.getvalue()).decode('ascii')}


@app.post('/search/text')
def search_text(query: str = Form(...)):
    query = query.strip()
    if not query:
        raise HTTPException(status_code=400, detail='请输入英文描述。')
    lab = app.state.lab
    with model_lock:
        vector = lab.model.encode_text(query)
        scores = lab.model.similarity(lab.images, vector)[:, 0]
        return build_response(lab, scores)


@app.post('/search/image')
def search_image(image: UploadFile = File(...)):
    lab = app.state.lab
    try:
        with model_lock:
            vector = lab.model.encode_image(image.file)
            scores = lab.model.similarity(vector, lab.texts)[0]
            return build_response(lab, scores)
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status_code=400, detail='无法读取图片，请选择有效的图片文件。')
    finally:
        image.file.close()
