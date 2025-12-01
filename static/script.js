const fileInput = document.getElementById("fileInput");
const previewContainer = document.createElement("div");

fileInput.addEventListener("change", function() {
    const file = this.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            previewContainer.innerHTML = `<img src="${e.target.result}" width="300" style="border-radius:10px; margin-top:10px;">`;
            fileInput.parentNode.appendChild(previewContainer);
        };
        reader.readAsDataURL(file);
    }
});
