import './style.css'
import { Niivue } from '@niivue/niivue'

const VOLUME_URL = 'http://localhost:8020/data/volume.nii.gz'

document.querySelector('#app').innerHTML = `
  <canvas id="viewer"></canvas>
  <div id="status">loading...</div>
`

const statusEl = document.querySelector('#status')
const canvas = document.querySelector('#viewer')

// GPU raycasts the volume directly -- no mesh extraction, so this scales to
// full-resolution scan-sized data (see data_prep/build_nifti.py).
const nv = new Niivue({
  isColorbar: false,
  backColor: [0.043, 0.055, 0.078, 1],
})

async function main() {
  await nv.attachToCanvas(canvas)
  nv.setSliceType(nv.sliceTypeRender)
  await nv.loadVolumes([{ url: VOLUME_URL }])
  statusEl.textContent = 'drag to rotate, scroll to zoom'
}

main().catch((err) => {
  statusEl.textContent = `Failed to load volume: ${err.message}`
  console.error(err)
})
