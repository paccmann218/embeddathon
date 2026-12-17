"""Runs the test stand-in as a local server, to click through the screens before a key exists.

    python -m tests.fake_server          # http://127.0.0.1:9009/v1

It knows only the demo sentences below and says nothing about how well Param 2 works.
"""

from __future__ import annotations

import httpx
import uvicorn
from fastapi import FastAPI, Request, Response

from care import notes
from tests.fake_param2 import FakeParam2
from understand import intents

fake = FakeParam2()
for label, sentences in intents.examples().items():
    fake.means(f"intent:{label}", *sentences, closeness=0.9)
GAS = ["गैस की किताब कहाँ रखी है?", "गैस वाली कॉपी किधर है?"]
KEY = ["दूसरी चाबी किसके पास है?", "Who has the spare key to the house?"]
for text in GAS + KEY[:1]:
    fake.means("intent:ask_memory", text, closeness=0.7)
fake.means("gas book", *GAS, closeness=0.7)
fake.means("gas book", "The gas book is in the second drawer of the kitchen, under the electricity bills.")
fake.means("spare key", *KEY, closeness=0.7)
fake.means("spare key", "घर की दूसरी चाबी सुनीता आंटी के पास है।")
LUNCH = ["ಅಮ್ಮ ಮಧ್ಯಾಹ್ನ ಏನೂ ತಿನ್ನಲಿಲ್ಲ", "Did she eat lunch?"]
fake.means("no lunch", *LUNCH, *(notes.get("skipped_lunch")[lang] for lang in notes.LANGUAGES))

app = FastAPI()


@app.post("/v1/embeddings")
async def embeddings(request: Request) -> Response:
    out = fake.handle(httpx.Request("POST", "http://fake", content=await request.body()))
    return Response(out.content, media_type="application/json")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9009, log_level="warning")
