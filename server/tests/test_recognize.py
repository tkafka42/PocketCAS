"""Upload und Erkennung, mit einem Fake statt des echten Pix2Text-Modells."""

import io
import uuid

import pytest
from PIL import Image

from app.main import app
from ocr.recognizer import FormulaRecognizer, get_recognizer


class FakeModel:
    def __init__(self, text="\\mathrm{x^{2}}-4=0", score=0.95):
        self.text = text
        self.score = score
        self.seen_sizes = []

    def recognize(self, image):
        self.seen_sizes.append(image.size)
        return {"text": self.text, "score": self.score}


def use_model(model):
    recognizer = FormulaRecognizer(factory=lambda: model)
    recognizer.start()
    app.dependency_overrides[get_recognizer] = lambda: recognizer
    return model


@pytest.fixture(autouse=True)
def reset_overrides():
    yield
    app.dependency_overrides.pop(get_recognizer, None)


def png_bytes(size=(400, 120), mode="RGB", color="white"):
    buffer = io.BytesIO()
    image = Image.new(mode, size, color)
    if mode == "RGB":
        for x in range(60, 340):  # ein dunkler Strich als „Schrift“
            for y in range(55, 65):
                image.putpixel((x, y), (20, 20, 20))
    image.save(buffer, "PNG")
    return buffer.getvalue()


def upload(client, data, name="scan.png", content_type="image/png"):
    return client.post("/api/recognize", files={"file": (name, data, content_type)})


def test_recognize_returns_editable_expression(client):
    use_model(FakeModel())
    response = upload(client, png_bytes())
    assert response.status_code == 201
    body = response.json()
    assert body["rawLatex"] == "\\mathrm{x^{2}}-4=0"
    assert body["expression"] == "x^2-4=0"
    assert body["command"] is None
    assert body["warnings"] == []
    assert client.get(f"/api/images/{body['imageId']}").status_code == 200


def test_command_on_paper_is_preselected(client):
    use_model(FakeModel("\\mathrm{solve}(x^{2}=4,x)"))
    body = upload(client, png_bytes()).json()
    assert body["command"] == "solve"
    assert body["expression"] == "x^2=4,x"


def test_low_score_warns(client):
    use_model(FakeModel(score=0.3))
    assert "unsicher" in upload(client, png_bytes()).json()["warnings"][0]


def test_equation_system_lines(client):
    use_model(FakeModel("\\begin{cases}x+y=3\\\\x-y=1\\end{cases}"))
    body = upload(client, png_bytes()).json()
    assert body["lines"] == ["x+y=3", "x-y=1"]
    assert body["expression"] == "x+y=3 and x-y=1"


def test_image_is_cropped_and_downscaled(client):
    model = use_model(FakeModel())
    assert upload(client, png_bytes(size=(4000, 3000))).status_code == 201
    width, height = model.seen_sizes[-1]
    assert width <= 1600 and height <= 1600
    assert width < 1600  # auf die Schrift zugeschnitten, nicht das ganze Blatt


def test_transparent_drawing_works(client):
    use_model(FakeModel())
    assert upload(client, png_bytes(mode="RGBA", color=(0, 0, 0, 0))).status_code == 201


def test_rejects_wrong_type(client):
    use_model(FakeModel())
    response = upload(client, b"%PDF-1.4", name="a.pdf", content_type="application/pdf")
    assert response.status_code == 415
    assert response.json()["code"] == "UNSUPPORTED_TYPE"


def test_rejects_fake_image(client):
    use_model(FakeModel())
    response = upload(client, b"not really a png")
    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_IMAGE"


def test_rejects_too_large(client):
    use_model(FakeModel())
    response = upload(client, b"0" * (10 * 1024 * 1024 + 1))
    assert response.status_code == 413


def test_model_failure_is_reported(client):
    def broken():
        raise RuntimeError("kein Modell")

    recognizer = FormulaRecognizer(factory=broken)
    app.dependency_overrides[get_recognizer] = lambda: recognizer
    response = upload(client, png_bytes())
    assert response.status_code == 503
    assert response.json()["code"] == "OCR_UNAVAILABLE"


def test_recognize_needs_login(anonymous_client):
    anonymous_client.cookies.clear()
    assert upload(anonymous_client, png_bytes()).status_code == 401


def test_task_keeps_image_and_delete_removes_it(client):
    use_model(FakeModel())
    image_id = upload(client, png_bytes()).json()["imageId"]
    task_id = str(uuid.uuid4())
    created = client.post("/api/tasks", json={
        "id": task_id, "inputSource": "camera", "expression": "x^2-4=0", "imageId": image_id,
    })
    assert created.status_code == 201
    assert created.json()["hasImage"] is True
    assert created.json()["imageId"] == image_id
    assert client.delete(f"/api/tasks/{task_id}").status_code == 204
    assert client.get(f"/api/images/{image_id}").status_code == 404


def test_task_with_unknown_image(client):
    response = client.post("/api/tasks", json={
        "id": str(uuid.uuid4()), "inputSource": "camera", "expression": "1", "imageId": str(uuid.uuid4()),
    })
    assert response.status_code == 422
    assert response.json()["code"] == "IMAGE_NOT_FOUND"


def test_image_ids_must_be_uuids(client):
    assert client.get("/api/images/..%2F..%2Fetc%2Fpasswd").status_code in (404, 422)
