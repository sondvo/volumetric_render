import './style.css'
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const API_URL = 'http://localhost:8010/api/mesh'

document.querySelector('#app').innerHTML = `
  <canvas id="viewer"></canvas>
  <div id="status">loading...</div>
`

const statusEl = document.querySelector('#status')
const canvas = document.querySelector('#viewer')

const scene = new THREE.Scene()
scene.background = new THREE.Color(0x0b0e14)

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 5000)
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
renderer.setSize(window.innerWidth, window.innerHeight)
renderer.setPixelRatio(window.devicePixelRatio)

const controls = new OrbitControls(camera, renderer.domElement)
controls.enableDamping = true

scene.add(new THREE.AmbientLight(0xffffff, 0.5))
const keyLight = new THREE.DirectionalLight(0xffffff, 1.2)
keyLight.position.set(1, 1, 1)
scene.add(keyLight)
const fillLight = new THREE.DirectionalLight(0xffffff, 0.4)
fillLight.position.set(-1, -0.5, -1)
scene.add(fillLight)

function buildMesh(structure) {
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(structure.vertices, 3))
  geometry.setIndex(structure.faces)
  geometry.computeVertexNormals()

  const material = new THREE.MeshStandardMaterial({
    color: structure.color,
    flatShading: true,
    side: THREE.DoubleSide,
  })
  return new THREE.Mesh(geometry, material)
}

function frameCamera(object) {
  const box = new THREE.Box3().setFromObject(object)
  const center = box.getCenter(new THREE.Vector3())
  const size = box.getSize(new THREE.Vector3())
  const radius = Math.max(size.x, size.y, size.z) * 0.75

  controls.target.copy(center)
  camera.position.set(center.x + radius, center.y + radius, center.z + radius)
  camera.near = radius / 100
  camera.far = radius * 100
  camera.updateProjectionMatrix()
  controls.update()
}

async function loadMesh() {
  const res = await fetch(API_URL)
  if (!res.ok) throw new Error(`API returned ${res.status}`)
  const data = await res.json()

  const group = new THREE.Group()
  for (const structure of data.structures) {
    group.add(buildMesh(structure))
  }
  scene.add(group)
  frameCamera(group)

  statusEl.textContent = `${data.structures.length} structure(s) — drag to rotate, scroll to zoom`
}

loadMesh().catch((err) => {
  statusEl.textContent = `Failed to load mesh: ${err.message}`
  console.error(err)
})

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight
  camera.updateProjectionMatrix()
  renderer.setSize(window.innerWidth, window.innerHeight)
})

function animate() {
  requestAnimationFrame(animate)
  controls.update()
  renderer.render(scene, camera)
}
animate()
