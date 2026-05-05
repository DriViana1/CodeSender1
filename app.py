import os
import json
import re
import ast
from dotenv import load_dotenv
from twilio.rest import Client
from flask import Flask, request, session, jsonify
from cryptography.fernet import Fernet

load_dotenv()

ACC_SID = os.environ.get('TWILIO_ACCOUNT_SID')
AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_NUMBER = os.environ.get('TWILIO_SANDBOX_NUMBER')
MESSAGING_SERVICE_SID = os.environ.get('MESSAGING_SERVICE_SID')

client = Client(ACC_SID, AUTH_TOKEN)

app = Flask(__name__)

def convert_codeDict(code_sender):
    code_sender = re.sub(r'([{,]\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', code_sender)

    code_sender = re.sub(r':\s*([^,\{\}\n]+)', lambda m: f':"{m.group(1).strip()}"', code_sender)

    code_sender = re.sub(r':\s*(?=[,}])', r':""', code_sender)

    d = ast.literal_eval(code_sender)

    dict_variable=json.dumps({"1": str(d.get('dispositivo')),
                              "2": str(d.get('virtual_domain')),
                              "3": str(d.get('criador_regra')),
                              "4": str(d.get('acao_exec')),
                              "5": str(d.get('interface_origem')),
                              "6": str(d.get('interface_destino')),
                              "7": str(d.get('ip_origem')),
                              "8": str(d.get('ip_destino')),
                              "9": str(d.get('servico')),
                              "10": str(d.get('id_regra'))})

    return dict_variable


@app.route('/whatsapp_webhook', methods=['POST'])
def whatsapp_webhook():
    data = request.get_json()

    to_number = data.get('number')
    code_sender = data.get('code')
    content_id = data.get('content_id')

    if str(to_number).startswith('+55') and len(to_number) == 13:
        return  {"error":"Número inválido. Use o formato +55DDDNÚMERO."}, 400

    if not code_sender:
        content_variable = json.dumps({"1":""})
    elif len(code_sender) <= 8:
       content_variable=json.dumps({"1":code_sender})
    elif code_sender[0:12] != "{dispositivo":
       content_variable = json.dumps({"1":code_sender})
    else:
       content_variable = convert_codeDict(code_sender)

    try:
        message = client.messages.create(
            content_sid=content_id,
            to=f"whatsapp:{to_number}",
            from_=f'whatsapp:{TWILIO_NUMBER}',
            content_variables=content_variable
            )

        return {"Sucess": "Código enviado com sucesso"}, 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
        return {"error": "Código não enviado, parâmetro 'codigo' não identificado."}, 400


if __name__=='__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
