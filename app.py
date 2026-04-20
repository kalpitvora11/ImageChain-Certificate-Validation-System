from flask import Flask, render_template, request, redirect, url_for, send_file
import os
import uuid
from imagechain import ImageChain

app = Flask(__name__)
imagechain = ImageChain()

@app.route("/")
def home():
    """Render the home page with the imagechain."""
    # Reload the blockchain from MongoDB
    imagechain.chain = imagechain.load_from_mongodb()
    
    # Verify the blockchain integrity
    is_valid = imagechain.verify_chain_real_time()
    
    return render_template("index.html", chain=imagechain.chain, is_valid=is_valid)

@app.route("/upload", methods=["POST"])
def upload():
    """Handle image upload and add it to the imagechain."""
    if "file" not in request.files:
        return redirect(url_for("home"))
    file = request.files["file"]
    if file.filename == "":
        return redirect(url_for("home"))
    
    # Save the uploaded file temporarily
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, file.filename)
    file.save(file_path)
    
    # Add the image to the blockchain
    # Add the image to the blockchain
    new_block, is_duplicate = imagechain.add_block(file_path)

    # Clean up the temporary file
    os.remove(file_path)

    return redirect(url_for(
        "view_block",
        file_hash=new_block["file_hash"],
        status="exists" if is_duplicate else "new"
    ))

from flask import send_file
import io

import io

@app.route("/image/<file_id>")
def get_image(file_id):
    try:
        image_data = imagechain.get_image_bytes_from_mongodb(file_id)

        return send_file(
            io.BytesIO(image_data),
            mimetype="image/png"
        )

    except Exception as e:
        return str(e), 404

@app.route("/about")
def about():
    return render_template("about.html")

from flask import request  # make sure this is imported

@app.route("/block/<file_hash>")
def view_block(file_hash):
    imagechain.chain = imagechain.load_from_mongodb()
    
    # 🔥 get status from URL
    status = request.args.get("status")
    
    filtered_blocks = [
        block for block in imagechain.chain
        if block["file_hash"] == file_hash
    ]
    
    is_valid = imagechain.verify_chain_real_time()
    
    return render_template(
        "index.html",
        chain=filtered_blocks,
        is_valid=is_valid,
        status=status   # 🔥 pass to frontend
    )

if __name__ == "__main__":
    app.run(debug=True)
