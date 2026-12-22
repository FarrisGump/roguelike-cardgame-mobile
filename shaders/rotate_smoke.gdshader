shader_type canvas_item;
// Orientation flip: the screen only rotates into place (no scaling, no other motion),
// turning the same way the phone turned, and black pixel smoke trails off the phone's
// bottom onto the bluish background behind the screen, opposite to the turn.
// progress runs past 1 so the last smoke can clear after the turn ends.
// progress 0 = still turned sideways, 1 = settled. dir +1 = turns clockwise on screen.
// The smoke is snapped to the game's 6px pixel grid; the screen keeps full resolution.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float dir = 1.0;
uniform float pixel = 6.0;
uniform vec4 void_col : source_color = vec4(0.106, 0.09, 0.2, 1.0);     // #1b1733
uniform vec4 ink : source_color = vec4(0.02, 0.016, 0.04, 1.0);         // #05040a
uniform vec4 smoke : source_color = vec4(0.051, 0.047, 0.118, 1.0);     // #0d0c1e
uniform vec4 rim_light : source_color = vec4(0.235, 0.227, 0.424, 1.0); // #3c3a6c

const float HALF_PI = 1.5707963;
const int STEPS = 40;        // smoke puffs sampled along each tail
const float SPAN = 0.55;     // how long smoke lives (progress units)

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

// Spin curve: a steady, smooth turn with no bounce.
float turn(float s) {
	s = clamp(s, 0.0, 1.0);
	return s * s * (3.0 - 2.0 * s);
}
float angle_at(float s) { return -dir * HALF_PI * (1.0 - turn(s)); }
vec2 to_slab(vec2 p, float th) {
	float c = cos(th); float s = sin(th);
	return vec2(c * p.x + s * p.y, -s * p.x + c * p.y);
}
// >0 inside the screen, in pixels from its edge
float inside(vec2 q, vec2 half_res) {
	vec2 d = half_res - abs(q);
	return min(d.x, d.y);
}

// Black smoke on the bluish background behind the turning screen. The bottom part of
// the phone sheds it from the sides that are moving away from the background (the
// trailing sides), so it is left behind the bottom of the screen, opposite to the turn,
// spreading and breaking up. P is in window space (the background's 6px pixel grid).
float smoke_at(vec2 P, vec2 half_res, vec2 cell) {
	bool land = half_res.x > half_res.y;
	float t = TIME;
	float dens = 0.0;
	for (int i = 1; i <= STEPS; i++) {
		float age = float(i) / float(STEPS) * SPAN;
		float s = progress - age;
		if (s < 0.0) break;
		float rate = max(6.0 * s * (1.0 - s) / 1.2, 0.0);    // more smoke while it turns fast, none once settled
		vec2 j = vec2(fbm(P / 50.0 + vec2(age * 6.0, t * 0.9)),
					  fbm(P / 50.0 + vec2(5.2 - t * 0.7, age * 6.0))) - 0.5;
		vec2 q2 = to_slab(P + j * (24.0 + age * 200.0), angle_at(s));
		vec2 qb = clamp(q2, -half_res, half_res);             // nearest point on the screen's edge then
		float dist = abs(inside(q2, half_res));               // px from that edge
		// how far toward the phone's bottom that edge point is (0 middle .. 1 bottom)
		float bottom = land ? -dir * qb.x / half_res.x : qb.y / half_res.y;
		// is that edge point moving away from the background (trailing)?
		vec2 nrm = (half_res.x - abs(qb.x) < half_res.y - abs(qb.y)) ? vec2(sign(qb.x), 0.0) : vec2(0.0, sign(qb.y));
		vec2 vel = dir * vec2(-qb.y, qb.x);
		float trailing = clamp(-dot(normalize(vel + 1e-4), nrm) * 3.0, 0.0, 1.0);
		float band = 40.0 + age * 300.0;
		float life = pow(1.0 - age / SPAN, 0.5);
		dens = max(dens, rate * life * trailing * smoothstep(-0.25, 0.25, bottom) * (1.0 - dist / band));
	}
	float n = fbm(cell / 6.0 + vec2(t * 1.4, -t * 0.8));
	return dens - (n * 0.35 + 0.08);
}
vec3 smoke_col(float d, vec3 under) {
	if (d <= 0.0) return under;
	if (d > 0.22) return ink.rgb;
	if (d < 0.045) return rim_light.rgb;       // thin lit fringe
	return smoke.rgb;
}

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 half_res = res * 0.5;
	float th = angle_at(progress);
	// the screen itself: only rotated, at full size and full resolution, in front
	vec2 q = to_slab(SCREEN_UV * res - half_res, th);
	if (inside(q, half_res) > 0.0) {
		COLOR = vec4(texture(screen_tex, q / res + 0.5).rgb, 1.0);
	} else {
		// the background behind it, where the smoke trail shows
		vec2 cell = floor(SCREEN_UV * res / pixel);
		vec2 P = (cell + 0.5) * pixel - half_res;
		COLOR = vec4(smoke_col(smoke_at(P, half_res, cell), void_col.rgb), 1.0);
	}
}
