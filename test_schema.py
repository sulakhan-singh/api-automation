import jsonschema
import requests

def test_product_response_schema(api_url):
    response = requests.post(api_url + "/products", json={"name":"Mug","quantity":2}, timeout=5)
    assert response.status_code == 201
    jsonschema.validate(response.json(), {
        "type":"object", "required":["id","name","quantity"],
        "properties":{"id":{"type":"integer","minimum":1},
                      "name":{"type":"string","minLength":1,"maxLength":80},
                      "quantity":{"type":"integer","minimum":0,"maximum":100}}
    })

