"""
Pruebas para la autenticación de la aplicación.
Incluye pruebas para login, registro, endpoints protegidos y renovación de tokens.
"""
import json
import pytest
import time

def test_login_success(client, test_user):
    """Prueba un inicio de sesión exitoso."""
    response = client.post('/api/auth/login', 
        json={
            'email': 'test@example.com',
            'password': 'password123'
        }
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'access_token' in data
    assert 'refresh_token' in data
    assert 'user' in data
    assert data['user']['email'] == 'test@example.com'
    assert data['user']['username'] == 'testuser'

def test_login_invalid_credentials(client, test_user):
    """Prueba un inicio de sesión fallido."""
    response = client.post('/api/auth/login', 
        json={
            'email': 'test@example.com',
            'password': 'wrong_password'
        }
    )
    assert response.status_code == 401
    data = json.loads(response.data)
    assert 'error' in data

def test_login_missing_fields(client):
    """Prueba un inicio de sesión con campos faltantes."""
    # Sin email
    response = client.post('/api/auth/login', 
        json={'password': 'password123'}
    )
    assert response.status_code == 400
    
    # Sin contraseña
    response = client.post('/api/auth/login', 
        json={'email': 'test@example.com'}
    )
    assert response.status_code == 400

def test_register_success(client):
    """Prueba un registro exitoso."""
    response = client.post('/api/auth/register', 
        json={
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'password123',
            'name': 'New User'
        }
    )
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'message' in data
    assert data['message'] == 'Usuario registrado correctamente'

def test_register_duplicate(client, test_user):
    """Prueba un registro con email duplicado."""
    response = client.post('/api/auth/register', 
        json={
            'username': 'different',
            'email': 'test@example.com',  # Email ya existente
            'password': 'password123',
            'name': 'Duplicate User'
        }
    )
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data

def test_protected_endpoint_without_token(client):
    """Prueba un endpoint protegido sin token."""
    response = client.get('/api/auth/me')
    assert response.status_code == 401

def test_protected_endpoint_with_token(client, auth_token):
    """Prueba un endpoint protegido con token."""
    response = client.get('/api/auth/me', 
        headers={'Authorization': f'Bearer {auth_token}'}
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['email'] == 'test@example.com'

def test_refresh_token(client, test_user):
    """Prueba la renovación de un token."""
    # Primer login para obtener tokens
    login_response = client.post('/api/auth/login', 
        json={
            'email': 'test@example.com',
            'password': 'password123'
        }
    )
    data = json.loads(login_response.data)
    refresh_token = data['refresh_token']
    
    # Renovar token
    response = client.post('/api/auth/refresh', 
        headers={'Authorization': f'Bearer {refresh_token}'}
    )
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'access_token' in data


def test_password_recovery_with_security_answer(client, auth_token):
    """La contraseña solo cambia con la respuesta de seguridad correcta."""
    response = client.post('/api/auth/security-question',
        json={'question': '¿Color favorito?', 'answer': 'Azul'},
        headers={'Authorization': f'Bearer {auth_token}'})
    assert response.status_code == 200

    response = client.get('/api/auth/get-security-question?username=testuser')
    assert response.get_json() == {'security_question': '¿Color favorito?'}

    payload = {'username': 'testuser', 'answer': 'rojo', 'new_password': 'NuevaClave123'}
    assert client.post('/api/auth/reset-password-answer', json=payload).status_code == 401

    payload['answer'] = ' azul '
    assert client.post('/api/auth/reset-password-answer', json=payload).status_code == 200
    response = client.post('/api/auth/login',
        json={'email': 'test@example.com', 'password': 'NuevaClave123'})
    assert response.status_code == 200


def test_password_recovery_locks_after_failures(client):
    """Tras varios fallos se bloquean los intentos."""
    assert client.get('/api/auth/get-security-question?username=nadie').status_code == 200
    payload = {'username': 'bloqueado', 'answer': 'x', 'new_password': 'NuevaClave123'}
    codes = [client.post('/api/auth/reset-password-answer', json=payload).status_code
             for _ in range(6)]
    assert codes == [401] * 5 + [429]


def test_recovery_code_endpoints_removed(client):
    """Ya no existe ningún endpoint que entregue códigos de recuperación."""
    for url in ('/api/auth/forgot-password', '/api/auth/check-security-answer'):
        response = client.post(url, json={'email': 'test@example.com'})
        assert 'recovery_code' not in response.get_data(as_text=True)
        assert response.status_code in (404, 405)
