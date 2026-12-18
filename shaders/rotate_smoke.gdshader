shader_type canvas_item;
// Orientation flip: the new screen spins into place like a physical slab, and black
// pixel smoke streams off its trailing corners in curling tails.
// progress 0 = still turned sideways, 1 = settled. dir +1 = spins clockwise on screen.
// Everything is snapped to the game's 6px pixel grid.
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float dir = 1.0;
uniform float pixel = 6.0;
uniform vec4 void_col : source_color = vec4(0.106, 0.09, 0.2, 1.0);     // #1b1733
uniform vec4 ink : source_color = vec4(0.02, 0.016, 0.04, 1.0);         // #05040a
uniform vec4 smoke : source_color = vec4(0.051, 0.047, 0.118, 1.0);     // #0d0c1e
uniform vec4 rim_light : source_color = vec4(0.235, 0.227, 0.424, 1.0); // #3c3a6c
uniform vec4 edge_glow : source_color = vec4(0.42, 0.38, 0.66, 1.0);    // #6b61a8

const float HALF_PI = 1.5707963;
const int STEPS = 48;        // how many past positions of the slab leave smoke
const float SPAN = 0.6;      // how far back in the turn the tail reaches (progress units)

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0; float a = 0.5;
	for (int i = 0; i < 3; i++) { v += noise(p) * a; p *= 2.03; a *= 0.5; }
	return v;
}

// Spin curve: heavy start (inertia), fast middle, a small overshoot, then it settles.
float turn(float s) {
	s = clamp(s, 0.0, 1.0);
	if (s < 0.72) {
		float v = s / 0.72;
		return 1.07 * v * v * (3.0 - 2.0 * v);
	}
	float v = (s - 0.72) / 0.28;
	return 1.0 + 0.07 * cos(v * 4.712389) * (1.0 - v);
}
float angle_at(float s) { return -dir * HALF_PI * (1.0 - turn(s)); }
// Shrink while sideways so the whole slab fits the window, and lift it off (smaller)
// mid-turn so its corners and their smoke tails sweep through open space.
float scale_at(float s, vec2 res) {
	float m = min(res.x, res.y) / max(res.x, res.y);
	float fit = mix(1.0, m, abs(sin(angle_at(s))));
	float lift = 1.0 - 0.32 * sin(3.1415927 * clamp(turn(s), 0.0, 1.0));
	return fit * lift;
}
vec2 to_slab(vec2 p, float th, float k) {
	float c = cos(th); float s = sin(th);
	return vec2(c * p.x + s * p.y, -s * p.x + c * p.y) / k;
}
// >0 inside the slab, in pixels from its edge
float inside(vec2 q, vec2 half_res) {
	vec2 d = half_res - abs(q);
	return min(d.x, d.y);
}

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 cell = floor(SCREEN_UV * res / pixel);
	vec2 P = (cell + 0.5) * pixel - res * 0.5;       // centred, y down, snapped
	vec2 half_res = res * 0.5;

	float th = angle_at(progress);
	float k = scale_at(progress, res);
	vec2 q = to_slab(P, th, k);
	float in_now = inside(q, half_res);
	if (in_now > 0.0) {
		// the screen itself, rotated. A lit rim on its edge while it turns.
		vec2 suv = clamp(q / res + 0.5, vec2(0.0), vec2(1.0));
		vec3 col = texture(screen_tex, suv).rgb;
		float spin = abs(sin(th));
		if (in_now < pixel * 1.5 / k && spin > 0.02) col = mix(col, edge_glow.rgb, clamp(spin * 4.0, 0.0, 1.0));
		COLOR = vec4(col, 1.0);
	} else {
		// Each corner of the slab sheds smoke as it sweeps, so every trailing corner
		// drags a tail along its arc. Older smoke stays where it was shed, spreading
		// wider and breaking up until it fades.
		float t = TIME;
		float dens = 0.0;
		for (int i = 1; i <= STEPS; i++) {
			float age = float(i) / float(STEPS) * SPAN;
			float s = progress - age;
			if (s < 0.0) break;
			float pth = angle_at(s);
			float pk = scale_at(s, res);
			vec2 j = vec2(fbm(P / 60.0 + vec2(age * 7.0, t * 0.9)),
						  fbm(P / 60.0 + vec2(5.2 - t * 0.7, age * 7.0))) - 0.5;
			vec2 pp = P + j * (40.0 + age * 200.0);
			vec2 q2 = to_slab(pp, pth, pk);
			float dc = length(abs(q2) - half_res) * pk;           // px to nearest corner
			float de = max(-inside(q2, half_res), 0.0) * pk;      // px outside the edge
			float rad = 34.0 + age * 170.0;
			float life = pow(1.0 - age / SPAN, 0.5);
			float corner = 1.0 - dc / rad;
			float edge = (0.45 - de / (18.0 + age * 90.0)) * step(0.0, inside(q2, half_res) + 18.0 + age * 90.0);
			dens = max(dens, life * max(corner, edge * 0.35));
		}
		// the tails die away as the slab settles
		dens *= 1.0 - smoothstep(0.85, 1.0, progress);
		float n = fbm(cell / 6.0 + vec2(t * 1.4, -t * 0.8));
		float d = dens - (n * 0.4 + 0.12);
		vec3 col = void_col.rgb;
		if (d > 0.0) {
			// black smoke with a thin lit fringe
			col = smoke.rgb;
			if (d > 0.22) col = ink.rgb;
			else if (d < 0.045) col = rim_light.rgb;
		}
		COLOR = vec4(col, 1.0);
	}
}
