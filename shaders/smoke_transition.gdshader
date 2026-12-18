shader_type canvas_item;
// Black pixel smoke that rolls in from the edges and clears again.
// progress 0 = clear, 1 = fully covered. Snapped to the game's 6px pixel grid.
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float pixel = 6.0;
uniform vec4 smoke : source_color = vec4(0.051, 0.047, 0.118, 1.0);   // #0d0c1e
uniform vec4 rim : source_color = vec4(0.106, 0.09, 0.2, 1.0);       // #1b1733
uniform vec4 rim_light : source_color = vec4(0.235, 0.227, 0.424, 1.0); // #3c3a6c
// mode 0: smoke closes in from the edges (scene changes)
// mode 1: rotation sweep - the smoke clears like a turning clock hand, in the direction
//         the phone turned (dir +1 = clockwise on screen, -1 = counter-clockwise),
//         leaving wispy streaks trailing behind the front.
uniform int mode = 0;
uniform float dir = 1.0;
uniform float start_angle = -1.5708;   // where the sweep begins (top of the screen)

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0; float a = 0.5;
	for (int i = 0; i < 4; i++) { v += noise(p) * a; p *= 2.03; a *= 0.5; }
	return v;
}

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 px = floor(FRAGCOORD.xy / pixel);
	vec2 uv = px * pixel / res;
	float aspect = res.x / res.y;
	// distance to the nearest screen edge, so smoke closes in from all sides
	vec2 e = min(uv, 1.0 - uv);
	float edge = min(e.x * aspect, e.y) * 2.0;           // 0 at edges .. ~1 centre
	float t = TIME * 0.6;
	float n = fbm(vec2(px.x / 9.0, px.y / 9.0) + vec2(t * 0.7, -t));
	float billow = fbm(vec2(px.x / 4.0, px.y / 4.0) - vec2(t * 1.3, t * 0.4));
	if (mode == 1) {
		vec2 c = (uv - 0.5) * vec2(aspect, 1.0);
		c.y = -c.y;                                   // FRAGCOORD y runs up; make +angle clockwise on screen
		float ang = atan(-c.y, c.x);
		float a = fract((ang - start_angle) * dir / 6.2831853);   // 0..1 along the sweep
		float r = length(c);
		// streaks: noise stretched along the direction of travel, drifting with the turn
		float sn = fbm(vec2(a * 5.0 - t * 0.8, r * 16.0));
		float wisp = fbm(vec2(a * 9.0 - t * 1.6, r * 28.0 + 3.0));
		float field = a + (sn - 0.5) * 0.16 + (n - 0.5) * 0.06;
		float swept = (1.0 - progress) * 1.3 - 0.15;        // how far the clear edge has turned
		float d = field - swept;
		if (d < 0.0) discard;
		// ragged back edge where the sweep started, so there's no straight seam
		if (swept > 0.0 && (1.0 - a) < min(swept, 0.12) * (0.4 + sn)) discard;
		float tail = 0.18;
		if (d < tail && wisp > d / tail * 0.9 + 0.1) discard;  // trailing wisps behind the front
		vec3 col = smoke.rgb;
		if (d < tail + 0.02) col = rim_light.rgb;
		else if (d < tail + 0.06) col = rim.rgb;
		COLOR = vec4(col, 1.0);
	} else {
		float field = edge * 1.25 + (n - 0.5) * 0.6 + (billow - 0.5) * 0.25;
		float front = progress * 1.45 - 0.2;
		float d = front - field;
		if (d < 0.0) discard;
		vec3 col = smoke.rgb;
		if (d < 0.05) col = rim_light.rgb;          // lit curl at the very front
		else if (d < 0.12) col = rim.rgb;
		COLOR = vec4(col, 1.0);
	}
}
