extends Node
class_name StageDB

static var _cache: Array = []

## Map stage number -> real asset folder under res://assets/stages/
## Format: { city_folder, neighborhood_folder }
static var STAGE_MAPS := [
	# 1-15 Tehran neighborhoods
	{"city": "tehran", "hood": "01_bazar"},
	{"city": "tehran", "hood": "02_lalehzar"},
	{"city": "tehran", "hood": "03_enghelab"},
	{"city": "tehran", "hood": "04_valiasr"},
	{"city": "tehran", "hood": "05_azadi"},
	{"city": "tehran", "hood": "06_tajrish"},
	{"city": "tehran", "hood": "07_vanak"},
	{"city": "tehran", "hood": "08_darband"},
	{"city": "tehran", "hood": "09_narmak"},
	{"city": "tehran", "hood": "10_punak"},
	{"city": "tehran", "hood": "11_shahrak_gharb"},
	{"city": "tehran", "hood": "12_saadatabad"},
	{"city": "tehran", "hood": "13_jordan"},
	{"city": "tehran", "hood": "14_yusefabad"},
	{"city": "tehran", "hood": "15_piruzi"},
	# 16-25 Karaj
	{"city": "karaj", "hood": "01_shohada"},
	{"city": "karaj", "hood": "02_azimieh"},
	{"city": "karaj", "hood": "03_gohardasht"},
	{"city": "karaj", "hood": "04_mehrshahr"},
	{"city": "karaj", "hood": "05_fardis"},
	{"city": "karaj", "hood": "06_baghestan"},
	{"city": "karaj", "hood": "07_hesarak"},
	{"city": "karaj", "hood": "08_jahanshahr"},
	{"city": "karaj", "hood": "09_golshahr"},
	{"city": "karaj", "hood": "10_shahinvila"},
	# 26-30 Mashhad
	{"city": "mashhad", "hood": "01_haram"},
	{"city": "mashhad", "hood": "02_ahmadabad"},
	{"city": "mashhad", "hood": "03_kuhsangi"},
	{"city": "mashhad", "hood": "04_bazar_reza"},
	{"city": "mashhad", "hood": "05_vakilabad"},
	# 31-35 Shiraz
	{"city": "shiraz", "hood": "01_zand"},
	{"city": "shiraz", "hood": "02_vakil"},
	{"city": "shiraz", "hood": "03_quran_gate"},
	{"city": "shiraz", "hood": "04_eram"},
	{"city": "shiraz", "hood": "05_maaliabad"},
	# 36-40 Yazd
	{"city": "yazd", "hood": "01_fahadan"},
	{"city": "yazd", "hood": "02_amirchakhmaq"},
	{"city": "yazd", "hood": "03_jameh"},
	{"city": "yazd", "hood": "04_dowlatabad"},
	{"city": "yazd", "hood": "05_safaieh"},
	# 41-45 Qom
	{"city": "qom", "hood": "01_haram"},
	{"city": "qom", "hood": "02_bazar"},
	{"city": "qom", "hood": "03_amin"},
	{"city": "qom", "hood": "04_safaieh"},
	{"city": "qom", "hood": "05_pardisan"},
	# 46-50 Isfahan
	{"city": "isfahan", "hood": "01_chaharbagh"},
	{"city": "isfahan", "hood": "02_naghsh_jahan"},
	{"city": "isfahan", "hood": "03_jolfa"},
	{"city": "isfahan", "hood": "04_hakim_nezami"},
	{"city": "isfahan", "hood": "05_zayandeh_rud"},
]

static func all() -> Array:
	if _cache.size() > 0:
		return _cache
	_cache = []
	for part in range(1, 5):
		var path := "res://data/stages_part%d.json" % part
		if FileAccess.file_exists(path):
			var f := FileAccess.open(path, FileAccess.READ)
			var data = JSON.parse_string(f.get_as_text())
			if typeof(data) == TYPE_ARRAY:
				for item in data:
					_cache.append(item)
	if _cache.is_empty():
		for i in range(1, 101):
			_cache.append({
				"n": i,
				"fa": "شهر %d" % i,
				"enemies": 2 + i / 12,
				"xp": 80 + i * 6,
				"brief": "پاک‌سازی منطقه را انجام دهید."
			})
	# Attach map paths to each stage
	for i in range(_cache.size()):
		var m := _map_for(i + 1)
		_cache[i]["city_folder"] = m.city
		_cache[i]["hood_folder"] = m.hood
		_cache[i]["street_path"] = "res://assets/stages/%s/%s/%s_layer_street.png" % [m.city, m.hood, m.hood]
		_cache[i]["far_path"] = "res://assets/stages/%s/%s_layer_far.png" % [m.city, m.city]
		_cache[i]["sky_path"] = "res://assets/stages/sky.png"
	return _cache

static func _map_for(n: int) -> Dictionary:
	var idx := (n - 1) % STAGE_MAPS.size()
	return STAGE_MAPS[idx]

static func get_stage(n: int) -> Dictionary:
	var list := all()
	if n < 1 or n > list.size():
		var m := _map_for(n)
		return {
			"n": n,
			"fa": "مرحله %d" % n,
			"enemies": 3,
			"xp": 100,
			"brief": "پاک‌سازی",
			"city_folder": m.city,
			"hood_folder": m.hood,
			"street_path": "res://assets/stages/%s/%s/%s_layer_street.png" % [m.city, m.hood, m.hood],
			"far_path": "res://assets/stages/%s/%s_layer_far.png" % [m.city, m.city],
			"sky_path": "res://assets/stages/sky.png",
		}
	return list[n - 1]
