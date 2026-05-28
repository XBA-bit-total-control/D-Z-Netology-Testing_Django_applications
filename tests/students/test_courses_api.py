from django_testing.settings import MAX_STUDENTS_PER_COURSE
from rest_framework.test import APIClient
from students.models import Course
from model_bakery import baker
import pytest


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def course_factory():
    def factory(*args, **kwargs):
        return baker.make(Course, *args, **kwargs)

    return factory


@pytest.mark.django_db
def test_getting_one_course(course_factory, api_client):
    course = course_factory(_quantity=1)[0]
    response = api_client.get(f"/api/v1/courses/{course.id}/")
    # Проверка на статус ответа, id и name
    assert response.status_code == 200, "The response status code is not 200"
    assert response.json()["id"] == course.id, \
        "The ID does not match the correct one"
    assert response.json()["name"] == course.name, \
        "The name doesn't match the correct one"


@pytest.mark.django_db
def test_getting_many_courses(course_factory, api_client):
    courses = course_factory(_quantity=5)
    response = api_client.get("/api/v1/courses/")
    # Проверка на статус ответа
    assert response.status_code == 200, "The response status code is not 200"
    # Сверка всех созданных записей
    for i, v in enumerate(response.json()):
        assert v["id"] == courses[i].id, \
            "The ID does not match the correct one"
        assert v["name"] == courses[i].name, \
            "The name doesn't match the correct one"


@pytest.mark.django_db
def test_filtration_by_id(course_factory, api_client):
    courses = course_factory(_quantity=7)
    # Что должно быть создано
    course_1 = courses[2]
    course_2 = courses[5]
    # Что нашлось в БД
    response_1 = api_client.get(f"/api/v1/courses/?id={course_1.id}")
    response_2 = api_client.get(f"/api/v1/courses/?id={course_2.id}")
    data_1 = response_1.json()[0]
    data_2 = response_2.json()[0]
    # Проверка на код ответа, id и name
    assert response_1.status_code == 200, "The response status code is not 200"
    assert response_2.status_code == 200, "The response status code is not 200"
    assert course_1.id == data_1["id"], \
        f"The ID does not match the correct value when filtering"
    assert course_1.name == data_1["name"], \
        "The name does not match the correct value when filtering"
    assert course_2.id == data_2["id"], \
        "The ID does not match the correct value when filtering"
    assert course_2.name == data_2["name"], \
        "The name does not match the correct value when filtering"


@pytest.mark.django_db
def test_filtration_by_name(course_factory, api_client):
    courses = course_factory(_quantity=7)
    # Что должно быть создано
    course_1 = courses[1]
    course_2 = courses[4]
    # Что нашлось в БД
    response_1 = api_client.get(f"/api/v1/courses/?name={course_1.name}")
    response_2 = api_client.get(f"/api/v1/courses/?name={course_2.name}")
    data_1 = response_1.json()[0]
    data_2 = response_2.json()[0]
    # Проверка на код ответа, id и name
    assert response_1.status_code == 200, "The response status code is not 200"
    assert response_2.status_code == 200, "The response status code is not 200"
    assert course_1.id == data_1["id"], \
        "The ID does not match the correct value when filtering"
    assert course_1.name == data_1["name"], \
        "The name does not match the correct value when filtering"
    assert course_2.id == data_2["id"], \
        "The ID does not match the correct value when filtering"
    assert course_2.name == data_2["name"], \
        "The name does not match the correct value when filtering"


@pytest.mark.django_db
def test_create_course(api_client):
    # Запрос на создание курса
    response_post = api_client.post(
        "/api/v1/courses/",
        data={"name": "Ear movement"},
        format="json"
    )
    data_post = response_post.json()
    # Получение созданного курса
    response_get = api_client.get(f"/api/v1/courses/{data_post["id"]}/")
    data_get = response_get.json()
    # Проверка на соответствие данных
    assert response_post.status_code == 201, "The response status code is not 201"
    assert data_post["name"] == "Ear movement", \
        "The name does not match the one that was transmitted"
    assert data_post["id"] == data_get["id"], \
        "The ID of the created object does not match the one recorded"
    assert data_post["name"] == data_get["name"], \
        "The name of the created object does not match the one recorded"


@pytest.mark.django_db
def test_updating_course_data(course_factory, api_client):
    course = course_factory(_quantity=1)
    # Проверка, что имя отличается от того, что будет задано
    assert course[0].name != "Lemon planting", "The name already has a changed meaning"
    # Запрос на изменение данных
    response = api_client.patch(
        f"/api/v1/courses/{course[0].id}/",
        data={"name": "Lemon planting"},
        format="json"
    )
    # Проверка выполненного запроса
    assert response.status_code == 200, "The response status code is not 200"
    assert response.json()["name"] == "Lemon planting", "The name has not been changed"


@pytest.mark.django_db
def test_deletion_course(course_factory, api_client):
    course = course_factory(_quantity=1)
    # Получаем курс для удаления
    response_before = api_client.get("/api/v1/courses/")
    data_before = response_before.json()
    # Проверяем что курс существует
    assert response_before.status_code == 200, "The response status code is not 200"
    assert len(data_before) == 1, \
        "No record has been created or more than one record has been created"
    # Запрос на удаление
    response_delete = api_client.delete(f"/api/v1/courses/{course[0].id}/")
    # Проверка статуса
    assert response_delete.status_code == 204, "The response status code is not 200"
    # Запрос на получение удаленного курса
    response_after = api_client.get("/api/v1/courses/")
    data_after = response_after.json()
    # Проверка, что курс был удален
    assert response_after.status_code == 200, "The response status code is not 200"
    assert len(data_after) == 0, "The record has not been deleted"


def test_value_of_maximum_number_of_students_in_course():
    assert MAX_STUDENTS_PER_COURSE == 20, \
        "The maximum number of students per course is incorrect"
