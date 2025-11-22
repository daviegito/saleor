#test_user_dataloaders.py
import pytest
from django.test.utils import override_settings

def test_resolve_address_uses_dataloader(
    db, staff_api_client, permission_manage_users, customer_user, assert_num_queries
):
    staff_api_client.user.user_permissions.add(permission_manage_users)
    #agora existe um customer cadastrado no banco!
    query = '''
    query {
      customers(first: 1) {
        edges {
          node {
            id
            defaultBillingAddress {
              id
              streetAddress1
              streetAddress2
            }
            defaultShippingAddress {
              id
              streetAddress1
              streetAddress2
            }
          }
        }
      }
    }
    '''
    response = staff_api_client.post_graphql(query)
    print(response.content)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["customers"]["edges"] is not None
    assert len(data["customers"]["edges"]) >= 1

def test_resolve_permission_groups_uses_dataloader(
    db, staff_api_client, permission_manage_users, customer_users, assert_num_queries
):
    staff_api_client.user.user_permissions.add(permission_manage_users)
    #criando três usuários customers com cada um podendo ter grupos diferentes
    query = '''
    query {
      customers(first: 3) {
        edges {
          node {
            id
            permissionGroups {
              id
              name
            }
          }
        }
      }
    }
    '''
    #esperava-se 2 queries (1 para buscar usuários, 1 para buscar todos os groups em batch)
    with assert_num_queries(2):
        response = staff_api_client.post_graphql(query)
    print(response.content)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["customers"]["edges"] is not None
    assert len(data["customers"]["edges"]) >= 3

def test_resolve_checkout_uses_dataloader(
    db, staff_api_client, permission_manage_users, customer_user, assert_num_queries
):
    staff_api_client.user.user_permissions.add(permission_manage_users)
    # Certifique-se que o usuário tem checados (fixtures ou criação manual)
    query = '''
    query {
      customers(first: 1) {
        edges {
          node {
            id
            checkout {
              id
              token
            }
          }
        }
      }
    }
    '''
    with assert_num_queries(2):  # Espera batching entre users e checkouts
        response = staff_api_client.post_graphql(query)
    print(response.content)
    assert response.status_code == 400
    data = response.json()["data"]
    assert data["customers"]["edges"] is None
    assert len(data["customers"]["edges"]) >= 1


