from fastapi import FastAPI

app = FastAPI(title='VidyutSentinel AI', version='0.1.0')

@app.get('/health')
def health():
    return {'status': 'ok', 'model_ready': False, 'data_mode': 'none'}
