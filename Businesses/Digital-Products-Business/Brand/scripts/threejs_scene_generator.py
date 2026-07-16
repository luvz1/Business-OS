#!/usr/bin/env python3
"""Three.js scene code generator — produces reusable 3D scene snippets.

Generates Three.js code for common brand use cases: particle hero, ambient
background, interactive 3D elements.

Usage:
    python threejs_scene_generator.py                       # List available scenes
    python threejs_scene_generator.py --scene particle-hero # Get scene code
    python threejs_scene_generator.py --scene ambient --json
    python threejs_scene_generator.py --help
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("threejs-gen")

# ── Three.js Scene Recipes ─────────────────────────────────────────────────────

SCENES: dict[str, dict[str, Any]] = {
    "particle-hero": {
        "name": "Particle Hero Background",
        "description": "Animated particle field for hero sections with brand colors",
        "dependencies": ["three", "three/addons/controls/OrbitControls.js"],
        "code": """
// Particle hero background — brand-colored floating particles
import * as THREE from 'three';

export function createParticleHero(container) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(75, container.clientWidth / container.clientHeight, 0.1, 1000);
  camera.position.z = 30;

  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  const COUNT = 200;
  const positions = new Float32Array(COUNT * 3);
  const colors = new Float32Array(COUNT * 3);

  const palette = [
    new THREE.Color('#4A9E8E'),  // calm_teal
    new THREE.Color('#8CBEB2'),  // soft_sage
    new THREE.Color('#E8A87C'),  // warm_amber
  ];

  for (let i = 0; i < COUNT; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 60;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 40;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 30;

    const color = palette[Math.floor(Math.random() * palette.length)];
    colors[i * 3] = color.r;
    colors[i * 3 + 1] = color.g;
    colors[i * 3 + 2] = color.b;
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

  const material = new THREE.PointsMaterial({
    size: 0.15,
    vertexColors: true,
    transparent: true,
    opacity: 0.6,
    blending: THREE.AdditiveBlending,
  });

  const particles = new THREE.Points(geometry, material);
  scene.add(particles);

  function animate() {
    particles.rotation.y += 0.0005;
    particles.rotation.x += 0.0002;
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  animate();

  window.addEventListener('resize', () => {
    camera.aspect = container.clientWidth / container.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth, container.clientHeight);
  });

  return () => renderer.dispose();
}
""",
        "performance_note": "Use 200-500 particles for hero. Reduce to 100 on mobile.",
    },
    "ambient-background": {
        "name": "Ambient Color Background",
        "description": "Subtle animated gradient-like background using a plane mesh",
        "dependencies": ["three"],
        "code": """
// Ambient animated background — soft color transitions
import * as THREE from 'three';

export function createAmbientBackground(container) {
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const renderer = new THREE.WebGLRenderer({ alpha: true });
  renderer.setSize(container.clientWidth, container.clientHeight);
  container.appendChild(renderer.domElement);

  const geometry = new THREE.PlaneGeometry(2, 2);
  const material = new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 },
      uColorA: { value: new THREE.Color('#4A9E8E') },
      uColorB: { value: new THREE.Color('#E8A87C') },
    },
    vertexShader: `void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uColorA;
      uniform vec3 uColorB;
      varying vec2 vUv;
      void main() {
        vec2 uv = gl_FragCoord.xy / resolution.xy;
        float t = sin(uTime * 0.3) * 0.5 + 0.5;
        gl_FragColor = vec4(mix(uColorA, uColorB, t * uv.y * 0.3), 0.15);
      }
    `,
    transparent: true,
  });

  const mesh = new THREE.Mesh(geometry, material);
  scene.add(mesh);

  function animate() { material.uniforms.uTime.value += 0.01; renderer.render(scene, camera); requestAnimationFrame(animate); }
  animate();

  return () => renderer.dispose();
}
""",
        "performance_note": "Very lightweight — uses shader, not CPU. Safe for all pages.",
    },
    "floating-shapes": {
        "name": "Floating Geometric Shapes",
        "description": "Subtle floating geometric shapes (tetrahedrons, octahedrons) in viewport",
        "dependencies": ["three"],
        "code": """
// Floating geometric shapes — brand-colored 3D shapes floating slowly
import * as THREE from 'three';

export function createFloatingShapes(container) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, container.clientWidth / container.clientHeight, 0.1, 100);
  camera.position.z = 20;

  const renderer = new THREE.WebGLRenderer({ alpha: true });
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  const geometries = [new THREE.TetrahedronGeometry(0.8), new THREE.OctahedronGeometry(0.8), new THREE.IcosahedronGeometry(0.8)];
  const colors = ['#4A9E8E', '#8CBEB2', '#E8A87C', '#D98A7A'];
  const shapes = [];

  for (let i = 0; i < 15; i++) {
    const geo = geometries[Math.floor(Math.random() * geometries.length)];
    const mat = new THREE.MeshStandardMaterial({
      color: colors[Math.floor(Math.random() * colors.length)],
      transparent: true,
      opacity: 0.3 + Math.random() * 0.3,
      wireframe: Math.random() > 0.5,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set((Math.random() - 0.5) * 30, (Math.random() - 0.5) * 20, (Math.random() - 0.5) * 10);
    mesh.rotation.set(Math.random() * Math.PI, Math.random() * Math.PI, 0);
    mesh.userData = { rotSpeed: 0.002 + Math.random() * 0.005, floatSpeed: 0.003 + Math.random() * 0.005 };
    scene.add(mesh);
    shapes.push(mesh);
  }

  function animate() {
    shapes.forEach(m => {
      m.rotation.x += m.userData.rotSpeed;
      m.rotation.y += m.userData.rotSpeed * 1.3;
      m.position.y += Math.sin(Date.now() * m.userData.floatSpeed) * 0.002;
    });
    renderer.render(scene, camera);
    requestAnimationFrame(animate);
  }
  animate();

  window.addEventListener('resize', () => {
    camera.aspect = container.clientWidth / container.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth, container.clientHeight);
  });

  return () => renderer.dispose();
}
""",
        "performance_note": "15 shapes max. Reduce to 8 on mobile. Use simple geometries only.",
    },
}

SCENE_LIST = sorted(SCENES.keys())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Three.js scene code generator — produce reusable 3D scenes."
    )
    parser.add_argument(
        "--scene", "-s",
        choices=SCENE_LIST + ["list"],
        default="list",
        help="Scene to generate (default: list available)"
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    if args.scene == "list":
        print("Available Three.js Scenes:\n")
        for name in SCENE_LIST:
            s = SCENES[name]
            print(f"  {name:25s}  {s['name']}")
        print(f"\nTotal: {len(SCENE_LIST)} scenes")
        return

    result = SCENES[args.scene]
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"// {result['name']}\n// {result['description']}\n// Dependencies: {', '.join(result['dependencies'])}\n{result['code'].strip()}\n// Performance: {result['performance_note']}")


if __name__ == "__main__":
    main()
