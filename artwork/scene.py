"""Render the animated robot using offscreen OpenGL."""

from pathlib import Path
import moderngl
from PIL import Image

here = Path(__file__).resolve().parent


ctx = moderngl.create_standalone_context()
VTX = """#version 330
void main(){
  gl_Position=vec4(vec2((gl_VertexID<<1)&2, gl_VertexID&2)*2.-1.,0.,1.);
}"""
program = ctx.program(
    vertex_shader=VTX,
    fragment_shader=(here / "proxie.glsl").read_text(encoding="utf-8"),
)
mesh = ctx.vertex_array(program, [])
side = 1152
fb = ctx.simple_framebuffer((side, side), components=4)
fb.use()
program["resolution"] = (side, side)


def snap(t):
    program["time"] = t
    fb.clear(0.0, 0.0, 0.0, 0.0)
    mesh.render(vertices=3)
    return (
        Image.frombytes("RGBA", (side, side), fb.read(components=4))
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        .resize((576, 576), Image.Resampling.LANCZOS)
    )
