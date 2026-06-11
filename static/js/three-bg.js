// ═══════════════════════════════════════════════════
// AI Stale Fruit Detection — 3D Ambient Background
// Combines floating 3D fruits and glowing particles
// ═══════════════════════════════════════════════════

(function () {
    let scene, camera, renderer;
    let particleSystem, nebulaParticles;
    let fruits = [];
    let mouseX = 0, mouseY = 0;
    let targetX = 0, targetY = 0;
    const halfW = window.innerWidth / 2;
    const halfH = window.innerHeight / 2;

    if (typeof THREE === 'undefined') return;

    function init() {
        let container = document.getElementById('three-bg-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'three-bg-container';
            document.body.prepend(container);
        }
        
        // Push container deep into the background to prevent UI blocking
        Object.assign(container.style, {
            position: 'fixed',
            top: '0', left: '0',
            width: '100%', height: '100%',
            zIndex: '-100',
            pointerEvents: 'none',
            overflow: 'hidden'
        });

        // ── Scene ──
        scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(0x020617, 0.015);

        // ── Camera ──
        camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
        camera.position.z = 30;

        // ── Renderer ──
        renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, precision: 'highp' });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setClearColor(0x020617, 1);
        renderer.outputColorSpace = THREE.SRGBColorSpace;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.0;
        container.appendChild(renderer.domElement);

        // ── Lighting ──
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.4);
        scene.add(ambientLight);

        // Key light - Main directional light
        const keyLight = new THREE.DirectionalLight(0xffffff, 1.2);
        keyLight.position.set(15, 15, 15);
        keyLight.castShadow = true;
        keyLight.shadow.mapSize.width = 1024;
        keyLight.shadow.mapSize.height = 1024;
        scene.add(keyLight);

        // Fill light - Secondary directional light
        const fillLight = new THREE.DirectionalLight(0x87ceeb, 0.6);
        fillLight.position.set(-15, -10, 10);
        scene.add(fillLight);

        // Rim light - Back light for definition
        const rimLight = new THREE.PointLight(0x06b6d4, 1.0, 100);
        rimLight.position.set(0, 0, 20);
        scene.add(rimLight);

        // Enable shadows on renderer
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFShadowShadowMap;

        // ── Create layers ──
        createStarField();
        createNebula();
        create3DFruits();

        // ── Events ──
        document.addEventListener('mousemove', onMouseMove, { passive: true });
        window.addEventListener('resize', onResize);

        animate();
    }

    // ── Procedural glow texture ──
    function makeGlowTexture(r, g, b) {
        const c = document.createElement('canvas');
        c.width = 64; c.height = 64;
        const ctx = c.getContext('2d');
        const grad = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
        grad.addColorStop(0, `rgba(${r},${g},${b},1)`);
        grad.addColorStop(0.15, `rgba(${r},${g},${b},0.6)`);
        grad.addColorStop(0.5, `rgba(${r},${g},${b},0.15)`);
        grad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, 64, 64);
        return new THREE.CanvasTexture(c);
    }

    // ── Layer 1: Dense star field ──
    function createStarField() {
        const count = 200;
        const geo = new THREE.BufferGeometry();
        const pos = new Float32Array(count * 3);
        const sizes = new Float32Array(count);

        for (let i = 0; i < count; i++) {
            pos[i * 3]     = (Math.random() - 0.5) * 100;
            pos[i * 3 + 1] = (Math.random() - 0.5) * 80;
            pos[i * 3 + 2] = (Math.random() - 0.5) * 60 - 10;
            sizes[i] = Math.random() * 0.4 + 0.1;
        }

        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        geo.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

        const mat = new THREE.PointsMaterial({
            size: 0.35,
            map: makeGlowTexture(180, 220, 255),
            transparent: true,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
            opacity: 0.4
        });

        particleSystem = new THREE.Points(geo, mat);
        particleSystem.userData.vel = [];
        for (let i = 0; i < count; i++) {
            particleSystem.userData.vel.push({
                x: (Math.random() - 0.5) * 0.006,
                y: (Math.random() - 0.5) * 0.006,
                z: (Math.random() - 0.5) * 0.004
            });
        }
        scene.add(particleSystem);
    }

    // ── Layer 2: Soft nebula clouds ──
    function createNebula() {
        const count = 30;
        const geo = new THREE.BufferGeometry();
        const pos = new Float32Array(count * 3);

        for (let i = 0; i < count; i++) {
            pos[i * 3]     = (Math.random() - 0.5) * 70;
            pos[i * 3 + 1] = (Math.random() - 0.5) * 50;
            pos[i * 3 + 2] = (Math.random() - 0.5) * 30 - 15;
        }

        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));

        const mat = new THREE.PointsMaterial({
            size: 6,
            map: makeGlowTexture(16, 185, 129), // Green
            transparent: true,
            blending: THREE.AdditiveBlending,
            depthWrite: false,
            opacity: 0.05
        });

        nebulaParticles = new THREE.Points(geo, mat);
        nebulaParticles.userData.vel = [];
        for (let i = 0; i < count; i++) {
            nebulaParticles.userData.vel.push({
                x: (Math.random() - 0.5) * 0.003,
                y: (Math.random() - 0.5) * 0.003
            });
        }
        scene.add(nebulaParticles);
    }

    // ── Layer 3: Procedural 3D Fruits ──
    function create3DFruits() {
        const baseMaterialOpts = {
            roughness: 0.35,
            metalness: 0.05,
            clearcoat: 0.5,
            clearcoatRoughness: 0.15,
            transparent: true,
            opacity: 0.9,
            envMapIntensity: 1.2
        };

        // Apple - Red with glossy finish
        const appleGeo = new THREE.SphereGeometry(1.5, 64, 64);
        appleGeo.scale(1, 0.98, 1);
        const appleMat = new THREE.MeshPhysicalMaterial({ 
            color: 0xdc2626,
            ...baseMaterialOpts,
            roughness: 0.3,
            clearcoat: 0.6
        });
        appleGeo.castShadow = true;
        appleMat.shadowSide = THREE.FrontSide;
        spawnFruit(appleGeo, appleMat, 3);

        // Green Apple - Vibrant and fresh
        const gAppleMat = new THREE.MeshPhysicalMaterial({ 
            color: 0x7cb342,
            ...baseMaterialOpts,
            roughness: 0.32
        });
        spawnFruit(appleGeo, gAppleMat, 2);

        // Orange - Textured with slight bumps
        const orangeGeo = new THREE.SphereGeometry(1.4, 64, 64);
        const orangeMat = new THREE.MeshPhysicalMaterial({ 
            color: 0xf57c00,
            ...baseMaterialOpts,
            roughness: 0.38,
            bumpScale: 0.08,
            metalness: 0.03
        });
        orangeGeo.castShadow = true;
        spawnFruit(orangeGeo, orangeMat, 3);

        // Banana - Curved with smooth finish
        class BananaCurve extends THREE.Curve {
            constructor(scale = 1) { super(); this.scale = scale; }
            getPoint(t, optionalTarget = new THREE.Vector3()) {
                const tx = t * 3 - 1.5;
                const ty = Math.sin(t * Math.PI) * 1.5;
                const tz = 0;
                return optionalTarget.set(tx, ty, tz).multiplyScalar(this.scale);
            }
        }
        const bananaGeo = new THREE.TubeGeometry(new BananaCurve(1.2), 24, 0.42, 12, false);
        const bananaMat = new THREE.MeshPhysicalMaterial({ 
            color: 0xfbc02d,
            ...baseMaterialOpts,
            roughness: 0.25,
            clearcoat: 0.7,
            metalness: 0.02
        });
        bananaGeo.castShadow = true;
        spawnFruit(bananaGeo, bananaMat, 2);
    }

    function spawnFruit(geometry, material, count) {
        for (let i = 0; i < count; i++) {
            const mesh = new THREE.Mesh(geometry, material);
            
            // Shadow settings
            mesh.castShadow = true;
            mesh.receiveShadow = true;
            
            // Random position across the background
            mesh.position.set(
                (Math.random() - 0.5) * 60,
                (Math.random() - 0.5) * 40,
                -10 - Math.random() * 20
            );

            // Random rotation
            mesh.rotation.set(
                Math.random() * Math.PI,
                Math.random() * Math.PI,
                Math.random() * Math.PI
            );

            // Random velocity
            mesh.userData.velocity = new THREE.Vector3(
                (Math.random() - 0.5) * 0.02,
                (Math.random() - 0.5) * 0.02 + 0.01, // Bias slightly upward
                0
            );
            
            // Random rotation speed
            mesh.userData.rotSpeed = new THREE.Vector3(
                (Math.random() - 0.5) * 0.01,
                (Math.random() - 0.5) * 0.01,
                (Math.random() - 0.5) * 0.01
            );

            scene.add(mesh);
            fruits.push(mesh);
        }
    }

    // ── Mouse parallax ──
    function onMouseMove(e) {
        mouseX = (e.clientX - halfW) * 0.005;
        mouseY = (e.clientY - halfH) * 0.005;
    }

    // ── Resize ──
    function onResize() {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    }

    // ── Render loop ──
    function animate() {
        requestAnimationFrame(animate);

        // Smooth camera parallax
        targetX += (mouseX - targetX) * 0.05;
        targetY += (mouseY - targetY) * 0.05;
        camera.position.x = targetX;
        camera.position.y = -targetY;
        camera.lookAt(0, 0, 0);

        // Drift fruits
        fruits.forEach(fruit => {
            fruit.position.add(fruit.userData.velocity);
            fruit.rotation.x += fruit.userData.rotSpeed.x;
            fruit.rotation.y += fruit.userData.rotSpeed.y;
            fruit.rotation.z += fruit.userData.rotSpeed.z;

            // Screen wrap
            if (fruit.position.y > 25) fruit.position.y = -25;
            if (fruit.position.x > 35) fruit.position.x = -35;
            if (fruit.position.x < -35) fruit.position.x = 35;
        });

        // Drift star particles
        if (particleSystem) {
            const p = particleSystem.geometry.attributes.position.array;
            const v = particleSystem.userData.vel;
            for (let i = 0; i < v.length; i++) {
                const i3 = i * 3;
                p[i3]     += v[i].x;
                p[i3 + 1] += v[i].y;
                p[i3 + 2] += v[i].z;
                if (Math.abs(p[i3]) > 55)     v[i].x *= -1;
                if (Math.abs(p[i3 + 1]) > 45) v[i].y *= -1;
                if (Math.abs(p[i3 + 2]) > 40) v[i].z *= -1;
            }
            particleSystem.geometry.attributes.position.needsUpdate = true;
            particleSystem.rotation.y += 0.0003;
        }

        renderer.render(scene, camera);
    }

    // ── Init ──
    if (document.readyState === 'complete' || document.readyState === 'interactive') {
        init();
    } else {
        document.addEventListener('DOMContentLoaded', init);
    }
})();
