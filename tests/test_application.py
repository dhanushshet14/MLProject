import application


def test_home_page_returns_successful_response():
    response = application.app.test_client().get("/")

    assert response.status_code == 200
    assert b"Welcome to the home page" in response.data


def test_prediction_form_returns_successful_response():
    response = application.app.test_client().get("/predictdata")

    assert response.status_code == 200
    assert b"Student Exam Performance Prediction" in response.data


def test_prediction_post_renders_model_result(monkeypatch):
    received_features = {}

    class FakePredictPipeline:
        def predict(self, features):
            received_features["data"] = features
            return [72.5]

    monkeypatch.setattr(application, "PredictPipeline", FakePredictPipeline)
    response = application.app.test_client().post(
        "/predictdata",
        data={
            "gender": "female",
            "ethnicity": "group B",
            "parental_level_of_education": "bachelor's degree",
            "lunch": "standard",
            "test_preparation_course": "none",
            "reading_score": "74",
            "writing_score": "72",
        },
    )

    assert response.status_code == 200
    assert b"72.5" in response.data
    assert received_features["data"].iloc[0]["reading_score"] == 72
    assert received_features["data"].iloc[0]["writing_score"] == 74
