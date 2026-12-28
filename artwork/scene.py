"""A shared offscreen renderer for the pilot and the four project models."""

from pathlib import Path
import moderngl
from PIL import Image, ImageFilter, ImageChops

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
VERTEX = """#version 330
void main(){
    gl_Position=vec4(vec2((gl_VertexID<<1)&2, gl_VertexID&2)*2.-1.,0.,1.);
}"""


class Studio:
    def __init__(self, mode, side):
        self.ctx = moderngl.create_standalone_context()
        self.side = side
        code = (HERE / "studio.glsl").read_text(encoding="utf-8")
        code = code.replace("#version 330", f"#version 330\n#define MODE {mode}")
        for name in ["pilot", "models"]:
            path = HERE / (name + ".glsl")
            code = code.replace(
                '#include "' + name + '.glsl"',
                path.read_text(encoding="utf-8") if path.exists() else "",
            )
        self.prog = self.ctx.program(vertex_shader=VERTEX, fragment_shader=code)
        self.vao = self.ctx.vertex_array(self.prog, [])
        self.fb = self.ctx.simple_framebuffer((side * 2, side * 2), components=4)
        self.fb.use()
        self.prog["resolution"] = self.fb.size

    def render(self, t):
        self.prog["t"] = t
        self.fb.clear(0.0, 0.0, 0.0, 0.0)
        self.vao.render(vertices=3)
        return (
            Image.frombytes("RGBA", self.fb.size, self.fb.read(components=4))
            .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            .resize((self.side, self.side), Image.Resampling.LANCZOS)
        )

    def close(self):
        self.vao.release()
        self.fb.release()
        self.prog.release()
        self.ctx.release()


def bloom(im, radius=6):
    rgb = im.convert("RGB")
    hot = rgb.point([max(0, round((x - 188) * 0.75)) for x in range(256)] * 3)
    return ImageChops.add(rgb, hot.filter(ImageFilter.GaussianBlur(radius)))
