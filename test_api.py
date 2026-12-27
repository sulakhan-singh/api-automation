import pytest
import requests

def test_product_lifecycle(api_url):
    url = api_url + "/products"
    response = requests.post(url, json={"name": "Notebook", "quantity": 5})
    assert response.status_code == 201
    product = response.json()
    assert set(product) == {"id", "name", "quantity"}
    item = f"{url}/{product['id']}"
    assert requests.get(item).json() == product
    assert requests.put(item, json={"name": "Pad", "quantity": 8}).status_code == 200
    assert requests.patch(item, json={"quantity": 9}).json()["quantity"] == 9
    assert requests.delete(item).status_code == 200
    assert requests.get(item).status_code == 404

@pytest.mark.parametrize("quantity,expected", [(-1,400),(0,201),(100,201),(101,400),("1",400)])
def test_quantity_boundaries(api_url, quantity, expected):
    response = requests.post(api_url + "/products", json={"name":"Mug","quantity":quantity})
    assert response.status_code == expected

