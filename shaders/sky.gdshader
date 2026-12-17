shader_type canvas_item;
// Vibrant chakra sky: gradient in the floor's ramp, drifting nebula bands, a glow behind the alien.
// Posterised with an ordered (Bayer) dither so it stays pixel-art.
uniform vec4 top_color : source_color = vec4(0.06, 0.29, 0.24, 1.0);
uniform vec4 bottom_color : source_color = vec4(0.09, 0.63, 0.35, 1.0);
uniform vec4 glow_color : source_color = vec4(0.37, 0.88, 0.42, 1.0);
uniform vec4 nebula_color : source_color = vec4(1.0, 0.56, 0.69, 1.0);
uniform float glow_strength = 0.55;
uniform vec2 glow_center = vec2(0.5, 0.43);
uniform float awaken = 0.0;
uniform float steps = 14.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float bayer4(vec2 p) {
	int x = int(mod(p.x, 4.0));
	int y = int(mod(p.y, 4.0));
	int m[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	return (float(m[y * 4 + x]) + 0.5) / 16.0;
}

void fragment() {
	vec2 px = floor(FRAGCOORD.xy);
	vec2 uv = UV;
	vec3 col = mix(top_color.rgb, bottom_color.rgb, smoothstep(0.0, 1.0, uv.y));
	// nebula: two slow noise layers, banded
	float n = noise(uv * vec2(3.0, 5.0) + vec2(TIME * 0.02, 0.0)) * 0.6
			+ noise(uv * vec2(7.0, 11.0) - vec2(0.0, TIME * 0.03)) * 0.4;
	float neb = smoothstep(0.55, 0.8, n) * (1.0 - uv.y * 0.6);
	col = mix(col, nebula_color.rgb, neb * 0.35);
	// glow behind the alien, with a darker rim so his outline reads
	vec2 d = (uv - glow_center) * vec2(1.0, 1.75);
	float r = length(d);
	float glow = clamp(1.0 - r * (1.9 - awaken * 0.5), 0.0, 1.0);
	glow = glow * glow * (glow_strength + awaken * 0.35) * (0.88 + 0.12 * sin(TIME * 1.5708));
	col = mix(col, glow_color.rgb, glow);
	// posterise with dither
	vec3 q = col * steps + (bayer4(px) - 0.5);
	col = floor(q + 0.5) / steps;
	COLOR = vec4(col, 1.0);
}
