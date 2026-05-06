"""
Micro-servico para descriptografar PDFs protegidos por senha.
Recebe PDF em base64 + senha, retorna PDF limpo (sem senha) em base64.

Deploy gratuito: Render.com, Railway.app, ou Fly.io
"""
from flask import Flask, jsonify, request
import pikepdf
import base64
import io

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/decrypt", methods=["POST"])
def decrypt():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Body vazio"}), 400

        pdf_base64 = data.get("pdf_base64", "")
        password = data.get("password", "")

        if not pdf_base64:
            return jsonify({"error": "pdf_base64 obrigatorio"}), 400

        pdf_bytes = base64.b64decode(pdf_base64)
        input_stream = io.BytesIO(pdf_bytes)
        output_stream = io.BytesIO()

        try:
            pdf = pikepdf.open(input_stream, password=str(password)) if password else pikepdf.open(input_stream)
            pdf.save(output_stream)
            pdf.close()

            return jsonify({
                "pdf_base64": base64.b64encode(output_stream.getvalue()).decode(),
                "decrypted": True,
                "original_size": len(pdf_bytes),
                "decrypted_size": len(output_stream.getvalue())
            })

        except pikepdf.PasswordError:
            return jsonify({"pdf_base64": pdf_base64, "decrypted": False, "error": "Senha incorreta"})

        except Exception as e:
            return jsonify({"pdf_base64": pdf_base64, "decrypted": False, "warning": str(e)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
