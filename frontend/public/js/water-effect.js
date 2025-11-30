const canvasEl = document.querySelector("#hero-canvas");
const devicePixelRatio = Math.min(window.devicePixelRatio, 2);

const params = {
  blueish: 0.3,
  scale: 7,
  illumination: 0.15,
  surfaceDistortion: 0.05,
  waterDistortion: 0.03,
};

let image, uniforms;
const gl = initShader();
updateUniforms();
loadImage("public/Images/doctor.jpg");
render();

let resizeTimeout;
window.addEventListener("resize", () => {
  clearTimeout(resizeTimeout);
  resizeTimeout = setTimeout(resizeCanvas, 100);
});

function initShader() {
  const vsSource = document.getElementById("vertShader").innerHTML;
  const fsSource = document.getElementById("fragShader").innerHTML;

  const gl =
    canvasEl.getContext("webgl") || canvasEl.getContext("experimental-webgl");

  if (!gl) {
    console.error("WebGL is not supported by your browser.");
    return null;
  }

  function createShader(gl, sourceCode, type) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, sourceCode);
    gl.compileShader(shader);

    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      console.error(
        "An error occurred compiling the shaders: " +
          gl.getShaderInfoLog(shader)
      );
      gl.deleteShader(shader);
      return null;
    }

    return shader;
  }

  const vertexShader = createShader(gl, vsSource, gl.VERTEX_SHADER);
  const fragmentShader = createShader(gl, fsSource, gl.FRAGMENT_SHADER);

  function createShaderProgram(gl, vertexShader, fragmentShader) {
    const program = gl.createProgram();
    gl.attachShader(program, vertexShader);
    gl.attachShader(program, fragmentShader);
    gl.linkProgram(program);

    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      console.error(
        "Unable to initialize the shader program: " +
          gl.getProgramInfoLog(program)
      );
      return null;
    }

    return program;
  }

  const shaderProgram = createShaderProgram(gl, vertexShader, fragmentShader);
  uniforms = getUniforms(shaderProgram);

  function getUniforms(program) {
    let uniforms = [];
    let uniformCount = gl.getProgramParameter(program, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < uniformCount; i++) {
      let uniformName = gl.getActiveUniform(program, i).name;
      uniforms[uniformName] = gl.getUniformLocation(program, uniformName);
    }
    return uniforms;
  }

  const vertices = new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]);

  const vertexBuffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, vertexBuffer);
  gl.bufferData(gl.ARRAY_BUFFER, vertices, gl.STATIC_DRAW);

  gl.useProgram(shaderProgram);

  const positionLocation = gl.getAttribLocation(shaderProgram, "a_position");
  gl.enableVertexAttribArray(positionLocation);

  gl.bindBuffer(gl.ARRAY_BUFFER, vertexBuffer);
  gl.vertexAttribPointer(positionLocation, 2, gl.FLOAT, false, 0, 0);

  return gl;
}

function updateUniforms() {
  if (!gl || !uniforms) return;
  gl.uniform1f(uniforms.u_blueish, params.blueish);
  gl.uniform1f(uniforms.u_scale, params.scale);
  gl.uniform1f(uniforms.u_illumination, params.illumination);
  gl.uniform1f(uniforms.u_surface_distortion, params.surfaceDistortion);
  gl.uniform1f(uniforms.u_water_distortion, params.waterDistortion);
}

function loadImage(src) {
  image = new Image();
  image.crossOrigin = "anonymous";
  image.src = src;
  image.onload = () => {
    const imageTexture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, imageTexture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    gl.uniform1i(uniforms.u_image_texture, 0);
    resizeCanvas();
  };
}

function render() {
  if (!gl) return;
  const currentTime = performance.now();
  gl.uniform1f(uniforms.u_time, currentTime);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  requestAnimationFrame(render);
}

function resizeCanvas() {
  if (!image || !gl) return;
  const container = canvasEl.parentElement;
  const imgRatio = image.naturalWidth / image.naturalHeight;

  canvasEl.width = container.offsetWidth * devicePixelRatio;
  canvasEl.height = container.offsetHeight * devicePixelRatio;

  gl.viewport(0, 0, canvasEl.width, canvasEl.height);
  gl.uniform1f(uniforms.u_ratio, canvasEl.width / canvasEl.height);
  gl.uniform1f(uniforms.u_img_ratio, imgRatio);
}
