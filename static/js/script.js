// AI Stale Fruit Detection - Core UI Interactions

(function () {
    document.addEventListener("DOMContentLoaded", function () {
        const uploadBox = document.querySelector(".upload-box");
        const imageInput = document.getElementById("fruit-image");
        const previewImage = document.getElementById("preview-image");
        const form = document.querySelector("form");
        const resetButton = document.querySelector(".reset-btn");
        const uploadContent = document.querySelector(".upload-content");

        if (!uploadBox || !imageInput) return;

        // Trigger input click when card clicked
        uploadBox.addEventListener("click", function (e) {
            if (e.target !== imageInput) {
                imageInput.click();
            }
        });

        // Update preview helper
        function showPreview(file) {
            if (file && file.type.startsWith("image/")) {
                const reader = new FileReader();
                reader.onload = function (e) {
                    previewImage.src = e.target.result;
                    previewImage.style.display = "block";
                    if (uploadContent) {
                        uploadContent.style.opacity = "0.2";
                    }
                };
                reader.readAsDataURL(file);
            }
        }

        // Handle file input changes
        imageInput.addEventListener("change", function () {
            const file = imageInput.files[0];
            showPreview(file);
        });

        // Drag & Drop event handlers
        ["dragenter", "dragover"].forEach(eventName => {
            uploadBox.addEventListener(eventName, function (e) {
                e.preventDefault();
                e.stopPropagation();
                uploadBox.classList.add("dragover");
            }, false);
        });

        ["dragleave", "drop"].forEach(eventName => {
            uploadBox.addEventListener(eventName, function (e) {
                e.preventDefault();
                e.stopPropagation();
                uploadBox.classList.remove("dragover");
            }, false);
        });

        uploadBox.addEventListener("drop", function (e) {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {
                imageInput.files = files;
                showPreview(files[0]);
            }
        });

        // Reset click action
        if (resetButton) {
            resetButton.addEventListener("click", function () {
                previewImage.src = "";
                previewImage.style.display = "none";
                if (uploadContent) {
                    uploadContent.style.opacity = "1";
                }
            });
        }

        // Premium Scanning Analysis Overlay on Form Submit
        if (form) {
            form.addEventListener("submit", function (e) {
                if (!imageInput.files || imageInput.files.length === 0) {
                    return; // Let standard validation fire
                }

                e.preventDefault();

                // Create Overlay
                const overlay = document.createElement("div");
                overlay.style.position = "fixed";
                overlay.style.top = "0";
                overlay.style.left = "0";
                overlay.style.width = "100%";
                overlay.style.height = "100%";
                overlay.style.background = "rgba(3, 7, 18, 0.9)";
                overlay.style.zIndex = "9999";
                overlay.style.display = "flex";
                overlay.style.flexDirection = "column";
                overlay.style.justifyContent = "center";
                overlay.style.alignItems = "center";
                overlay.style.color = "white";
                overlay.style.backdropFilter = "blur(15px)";

                overlay.innerHTML = `
                    <div style="text-align: center; font-family: 'Rajdhani', sans-serif;">
                        <div class="spinner" style="
                            width: 80px;
                            height: 80px;
                            border: 4px solid rgba(16, 185, 129, 0.1);
                            border-top-color: #10b981;
                            border-radius: 50%;
                            animation: spin 1s infinite linear;
                            margin: 0 auto 30px;
                            box-shadow: 0 0 20px rgba(16, 185, 129, 0.3);
                        "></div>
                        <h2 style="font-size: 28px; font-weight: 700; letter-spacing: 1px; margin-bottom: 10px;">
                            AI STALE FRUIT SCANNER
                        </h2>
                        <p id="scan-status" style="color: #9ca3af; font-size: 14px; text-transform: uppercase; letter-spacing: 2px;">
                            Initializing Vision Transformer (ViT)...
                        </p>
                        <div style="
                            width: 300px;
                            height: 4px;
                            background: rgba(255, 255, 255, 0.05);
                            border-radius: 99px;
                            margin: 20px auto 0;
                            overflow: hidden;
                        ">
                            <div id="scan-progress-bar" style="
                                height: 100%;
                                width: 0%;
                                background: linear-gradient(90deg, #10b981, #06b6d4);
                                border-radius: 99px;
                                transition: width 0.3s ease;
                            "></div>
                        </div>
                    </div>
                    <style>
                        @keyframes spin {
                            0% { transform: rotate(0deg); }
                            100% { transform: rotate(360deg); }
                        }
                    </style>
                `;

                document.body.appendChild(overlay);

                // Simulate steps to look realistic and interactive
                const statusEl = document.getElementById("scan-status");
                const progressEl = document.getElementById("scan-progress-bar");
                const steps = [
                    { text: "Pre-processing input image...", pct: 20, delay: 300 },
                    { text: "Loading Vision Transformer (ViT-Tiny)...", pct: 45, delay: 700 },
                    { text: "Extracting patches & calculating embeddings...", pct: 70, delay: 1100 },
                    { text: "Running classification head...", pct: 90, delay: 1500 },
                    { text: "Finalizing predictions...", pct: 100, delay: 1800 }
                ];

                steps.forEach(step => {
                    setTimeout(() => {
                        statusEl.innerText = step.text;
                        progressEl.style.width = step.pct + "%";
                    }, step.delay);
                });

                // Submit Form after animations finish
                setTimeout(() => {
                    form.submit();
                }, 2100);
            });
        }
    });
})();