import requests
from flask import Flask, session, render_template, redirect, url_for
from base64 import b64encode
from database import select2

app = Flask(__name__)
app.secret_key = 'You will never quess'

@app.route('/')
def star_page():
    return 'Hello'

@app.route('/start')
def external_menu():
    if 'user_id' in session:
        return redirect(url_for('external_user_menu.html'))
    # make external API call
    login = 'login' # это заглушка
    password = 'password'
    response = requests.get(
        f'http://127.0.0.1:5002/find-user',
        headers={'Authorization': create_basic_auth_token(login, password)},
    )
    print('response', response)
    resp_json = response.json()
    print('resp_json', resp_json)
    if resp_json['status'] == 200:
        return save_in_session_and_redirect(resp_json['user'])
    else:
        return resp_json

def create_basic_auth_token(login, password):
    credentials_b64 = b64encode(f'{login}:{password}'.encode('ascii')).decode('ascii')

    ccc = b64encode(f'{login}:{password}'.encode('ascii'))
    print('ccc=', ccc)
    print('credentials_b64=', credentials_b64)
    token = f'Basic {credentials_b64}'
    return token

def save_in_session_and_redirect():
    session['user_id'] = user_dict['user_id']
    session['user_group'] = user_dict['user_group']
    session.permanent = True
    return redirect(url_for('external_menu'))

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=True)
