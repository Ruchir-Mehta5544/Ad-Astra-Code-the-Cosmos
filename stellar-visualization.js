let scene, camera, renderer, controls, starMesh, starLight;

// === SLIDER SYNC LOGIC ===
document.addEventListener("DOMContentLoaded", () => {
    const timeInput = document.getElementById("time-input");
    const timeSlider = document.getElementById("time-slider");

    // link sliders ↔ inputs
    const sync = (input, slider) => {
        input.addEventListener("input", () => slider.value = input.value);
        slider.addEventListener("input", () => input.value = slider.value);
    };

    sync(timeInput, timeSlider);
});

init();
for (let i = 0; i <= 200; i++) createStarfield();
animate();

async function init() {

    // Grab the canvas container from HTML
    const container = document.getElementById("canvas-container");

    // Create the scene
    scene = new THREE.Scene();

    // Add a camera
    camera = new THREE.PerspectiveCamera(
        60, // FOV
        container.clientWidth / container.clientHeight, // aspect ratio
        0.1, // near clipping
        1000 // far clipping 
    );
    camera.position.set(0, 0, 30);

    // Init grid
    const gridHelperx = new THREE.GridHelper(container.clientHeight, container.clientHeight / 2);
    gridHelperx.rotation.x = Math.PI / 2;

    const gridHelpery = new THREE.GridHelper(container.clientHeight, container.clientHeight / 2);
    gridHelpery.rotation = (0, Math.PI / 2, 0);

    const gridHelperz = new THREE.GridHelper(container.clientHeight, container.clientHeight / 2);
    gridHelperz.rotation.z = Math.PI / 2;

    [gridHelperx, gridHelpery, gridHelperz].forEach(g => {
    g.material.transparent = true;
    g.material.opacity = 0.4;
    });

    // === renderer ===
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    // === orbit controls (for rotation) and configure properly ===
    controls = new THREE.OrbitControls(camera, renderer.domElement);

    // === Background ===
    const spaceTexture = new THREE.TextureLoader().load('starfield-1.jpg');
    scene.background = spaceTexture;

    // === Star(s) ===
    const starColor = new THREE.Color(0xf2eb88);
    const emissiveColor = starColor.clone();

    let {h, s, l} = emissiveColor.getHSL({}); // get hue

    // Shift hue by -0.08 (~redder), clamp between 0 and 1
    h = (h - 0.1 + 1) % 1;
    emissiveColor.setHSL(h, s, l * 0.5); // slightly darker too

    const textureLoader = new THREE.TextureLoader();
    const starTexture = textureLoader.load('texture.jpg');
    const starMaterial = new THREE.MeshStandardMaterial({
        map: starTexture,
        emissive: emissiveColor, // gives a warm star glow
        emissiveIntensity: 1.5,
        color: starColor,    // overall star color
    });

    const starRadius = 2;   
    const starGeometry = new THREE.SphereGeometry(starRadius, 128, 128); //1st para indicates radius
    starMesh = new THREE.Mesh(starGeometry, starMaterial);
    scene.add(starMesh, gridHelperz, gridHelperx, gridHelpery);

    // === also added a corona by using a transparent sphere ===
    const glowGeometry = new THREE.SphereGeometry(starRadius*1.1, 128, 128);
    const glowMaterial = new THREE.MeshBasicMaterial({
        color: starColor,
        transparent: true,
        opacity: 0.3,
        blending: THREE.AdditiveBlending,
        side: THREE.BackSide,  // makes glow appear on the outside
    });

    const glowGeometry2 = new THREE.SphereGeometry(starRadius*1.8, 128, 128);
    const glowMaterial2 = new THREE.MeshBasicMaterial({
        color: starColor,
        transparent: true,
        opacity: 0.1,
        blending: THREE.AdditiveBlending,
        side: THREE.BackSide,  // makes glow appear on the outside
    });

    const glowMesh = new THREE.Mesh(glowGeometry, glowMaterial);
    glowMesh.position.copy(starMesh.position);

    const glowMesh2 = new THREE.Mesh(glowGeometry2, glowMaterial2);
    glowMesh2.position.copy(starMesh.position);
    scene.add(glowMesh, glowMesh2);

    // === Adding ambient light ===
    const ambient = new THREE.AmbientLight(0x404040, 3);

    scene.add(ambient);

    // === Resize Handling ===
    window.addEventListener("resize", onWindowResize);
}

function onWindowResize() {
    const container = document.getElementById("canvas-container");
    camera.aspect = container.clientWidth / container.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth, container.clientHeight);

    const gridHelperx = new THREE.GridHelper(container.clientHeight, container.clientHeight / 2);
    gridHelperx.rotation.x = Math.PI / 2;

    const gridHelpery = new THREE.GridHelper(container.clientHeight, container.clientHeight / 2);
    gridHelpery.rotation = (0, Math.PI / 2, 0);

    const gridHelperz = new THREE.GridHelper(container.clientHeight, container.clientHeight / 2);
    gridHelperz.rotation.z = Math.PI / 2;
}

function createStarfield() {
    const geometry = new THREE.SphereGeometry(0.175, 24, 24);
    const material = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const star = new THREE.Mesh(geometry, material);

    const [x, y, z] = Array(3).fill().map(() => THREE.MathUtils.randFloatSpread(100));
    star.position.set(x, y, z);
    scene.add(star);
}

function animate() {
    requestAnimationFrame(animate);

    // Slight rotation for a lively look
    starMesh.rotation.y += 0.01;
    starMesh.rotation.z += 0.02;

    controls.update();
    renderer.render(scene, camera);
}