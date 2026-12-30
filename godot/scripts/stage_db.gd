extends Node
class_name StageDB

static var _cache: Array = []

## Real Iranian neighborhoods with uploaded maps
static var STAGE_MAPS := [
	{"city": "tehran", "hood": "01_bazar", "fa": "تهران — بازار"},
	{"city": "tehran", "hood": "02_lalehzar", "fa": "تهران — لاله‌زار"},
	{"city": "tehran", "hood": "03_enghelab", "fa": "تهران — انقلاب"},
	{"city": "tehran", "hood": "04_valiasr", "fa": "تهران — ولیعصر"},
	{"city": "tehran", "hood": "05_azadi", "fa": "تهران — آزادی"},
	{"city": "tehran", "hood": "06_tajrish", "fa": "تهران — تجریش"},
	{"city": "tehran", "hood": "07_vanak", "fa": "تهران — ونک"},
	{"city": "tehran", "hood": "08_darband", "fa": "تهران — دربند"},
	{"city": "tehran", "hood": "09_narmak", "fa": "تهران — نارمک"},
	{"city": "tehran", "hood": "10_punak", "fa": "تهران — پونک"},
	{"city": "tehran", "hood": "11_shahrak_gharb", "fa": "تهران — شهرک غرب"},
	{"city": "tehran", "hood": "12_saadatabad", "fa": "تهران — سعادت‌آباد"},
	{"city": "tehran", "hood": "13_jordan", "fa": "تهران — جردن"},
	{"city": "tehran", "hood": "14_yusefabad", "fa": "تهران — یوسف‌آباد"},
	{"city": "tehran", "hood": "15_piruzi", "fa": "تهران — پیروزی"},
	{"city": "karaj", "hood": "01_shohada", "fa": "کرج — شهدا"},
	{"city": "karaj", "hood": "02_azimieh", "fa": "کرج — عظیمیه"},
	{"city": "karaj", "hood": "03_gohardasht", "fa": "کرج — گوهردشت"},
	{"city": "karaj", "hood": "04_mehrshahr", "fa": "کرج — مهرشهر"},
	{"city": "karaj", "hood": "05_fardis", "fa": "کرج — فردیس"},
	{"city": "karaj", "hood": "06_baghestan", "fa": "کرج — باغستان"},
	{"city": "karaj", "hood": "07_hesarak", "fa": "کرج — حصارک"},
	{"city": "karaj", "hood": "08_jahanshahr", "fa": "کرج — جهانشهر"},
	{"city": "karaj", "hood": "09_golshahr", "fa": "کرج — گلشهر"},
	{"city": "karaj", "hood": "10_shahinvila", "fa": "کرج — شاهین‌ویلا"},
	{"city": "mashhad", "hood": "01_haram", "fa": "مشهد — حرم"},
	{"city": "mashhad", "hood": "02_ahmadabad", "fa": "مشهد — احمدآباد"},
	{"city": "mashhad", "hood": "03_kuhsangi", "fa": "مشهد — کوهسنگی"},
	{"city": "mashhad", "hood": "04_bazar_reza", "fa": "مشهد — بازار رضا"},
	{"city": "mashhad", "hood": "05_vakilabad", "fa": "مشهد — وکیل‌آباد"},
	{"city": "shiraz", "hood": "01_zand", "fa": "شیراز — زند"},
	{"city": "shiraz", "hood": "02_vakil", "fa": "شیراز — وکیل"},
	{"city": "shiraz", "hood": "03_quran_gate", "fa": "شیراز — دروازه قرآن"},
	{"city": "shiraz", "hood": "04_eram", "fa": "شیراز — ارم"},
	{"city": "shiraz", "hood": "05_maaliabad", "fa": "شیراز — معالی‌آباد"},
	{"city": "yazd", "hood": "01_fahadan", "fa": "یزد — فهادان"},
	{"city": "yazd", "hood": "02_amirchakhmaq", "fa": "یزد — امیرچخماق"},
	{"city": "yazd", "hood": "03_jameh", "fa": "یزد — جامع"},
	{"city": "yazd", "hood": "04_dowlatabad", "fa": "یزد — دولت‌آباد"},
	{"city": "yazd", "hood": "05_safaieh", "fa": "یزد — صفائیه"},
	{"city": "qom", "hood": "01_haram", "fa": "قم — حرم"},
	{"city": "qom", "hood": "02_bazar", "fa": "قم — بازار"},
	{"city": "qom", "hood": "03_amin", "fa": "قم — امین"},
	{"city": "qom", "hood": "04_safaieh", "fa": "قم — صفائیه"},
	{"city": "qom", "hood": "05_pardisan", "fa": "قم — پردیسان"},
	{"city": "isfahan", "hood": "01_chaharbagh", "fa": "اصفهان — چهارباغ"},
	{"city": "isfahan", "hood": "02_naghsh_jahan", "fa": "اصفهان — نقش جهان"},
	{"city": "isfahan", "hood": "03_jolfa", "fa": "اصفهان — جلفا"},
	{"city": "isfahan", "hood": "04_hakim_nezami", "fa": "اصفهان — حکیم نظامی"},
	{"city": "isfahan", "hood": "05_zayandeh_rud", "fa": "اصفهان — زاینده‌رود"},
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
			var m := _map_for(i)
			_cache.append({
				"n": i,
				"fa": m.get("fa", "شهر %d" % i),
				"enemies": 2 + i / 12,
				"xp": 80 + i * 6,
				"brief": "پاک‌سازی منطقه را انجام دهید."
			})
	for i in range(_cache.size()):
		var m := _map_for(i + 1)
		var base := "res://assets/stages/%s/%s/" % [m.city, m.hood]
		# Prefer lighter screen jpg for mobile; fall back to street png
		var candidates := [
			base + "%s_screen_1.jpg" % m.hood,
			base + "%s_screen.jpg" % m.hood,
			base + "%s_layer_street.png" % m.hood,
		]
		var street := candidates[0]
		for c in candidates:
			if ResourceLoader.exists(c) or FileAccess.file_exists(c):
				street = c
				break
		var far := "res://assets/stages/%s/%s_layer_far.png" % [m.city, m.city]
		var far2 := "res://assets/stages/%s/%s_layer_sky.png" % [m.city, m.city]
		_cache[i]["city_folder"] = m.city
		_cache[i]["hood_folder"] = m.hood
		_cache[i]["street_path"] = street
		_cache[i]["far_path"] = far if (ResourceLoader.exists(far) or FileAccess.file_exists(far)) else far2
		_cache[i]["sky_path"] = "res://assets/stages/sky.png"
		if not _cache[i].has("fa") or str(_cache[i]["fa"]).begins_with("شهر"):
			_cache[i]["fa"] = m.get("fa", "مرحله %d" % (i + 1))
	return _cache

static func _map_for(n: int) -> Dictionary:
	var idx := (n - 1) % STAGE_MAPS.size()
	return STAGE_MAPS[idx]

static func get_stage(n: int) -> Dictionary:
	var list := all()
	if n < 1 or n > list.size():
		var m := _map_for(maxi(1, n))
		return {
			"n": n,
			"fa": m.get("fa", "مرحله %d" % n),
			"enemies": 3,
			"xp": 100,
			"brief": "پاک‌سازی",
			"street_path": "res://assets/stages/%s/%s/%s_screen.jpg" % [m.city, m.hood, m.hood],
			"far_path": "res://assets/stages/%s/%s_layer_far.png" % [m.city, m.city],
			"sky_path": "res://assets/stages/sky.png",
		}
	return list[n - 1]
