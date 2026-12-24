// Side view. +x forward, +y down, floor 0. Stride spans two steps.
// Coordinates are local drawing units, before camera and pixel rounding.
function gait(distance, running = true) {
  if (!Number.isFinite(distance)) throw new TypeError('distance')
  const stride = running ? 68 : 36
  const stance = running ? 0.30 : 0.56
  const phase = ((distance / stride) % 1 + 1) % 1
  const wave = Math.cos(4 * Math.PI * (phase - stance / 2))
  const hip = [0, running ? -25 + 2.1 * wave : -26 + 1.1 * wave]
  const length = 13
  function leg(p) {
    const down = p < stance
    const q = Math.max(0, (p - stance) / (1 - stance))
    const arc = Math.sin(Math.PI * q)
    const reach = stride * stance / 2
    const x = down ? reach - p * stride :
      -reach + 2 * reach * q * q * (3 - 2 * q) - (running ? 8 : 4) * Math.sin(2 * Math.PI * q)
    const y = -5 - (running ? 13 : 5) * arc * (1 + 0.26 * Math.cos(Math.PI * q))
    const dy = y - hip[1], d = Math.hypot(x, dy)
    if (d > length * 2 || d < 1e-8) throw new RangeError('unreachable ankle')
    const h = Math.sqrt(length * length - d * d / 4) / d
    return {knee:[x/2 + dy*h, hip[1] + dy/2 - x*h],
            ankle:[x,y], down, sole:[distance+x,y+5]}
  }
  return {hip, phase, L:leg(phase), R:leg((phase+.5)%1),
          swing:Math.cos(2*Math.PI*(phase+.04))}
}
module.exports = gait
