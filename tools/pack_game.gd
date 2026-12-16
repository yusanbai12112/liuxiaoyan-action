extends SceneTree

# Env: RES_ROOT = extracted res:// directory, PCK_OUT = output .pck path
func _init():
	var out_pck := OS.get_environment("PCK_OUT")
	var src_root := OS.get_environment("RES_ROOT")
	if out_pck == "" or src_root == "":
		print("PCK_OUT / RES_ROOT env missing")
		quit(1)
		return
	if src_root.ends_with("/"):
		src_root = src_root.substr(0, src_root.length() - 1)
	var packer := PCKPacker.new()
	var err := packer.pck_start(out_pck, 32)
	if err != OK:
		print("PCK_START_ERROR ", err)
		quit(1)
		return
	var files: Array[String] = []
	_collect_files(src_root, "", files)
	var added := 0
	for rel in files:
		var full := src_root + "/" + rel
		var r := packer.add_file("res://" + rel, full, false)
		if r != OK:
			print("ADD_ERROR ", rel, " ", r)
		else:
			added += 1
	var ferr := packer.flush(true)
	print("PACK_DONE files=", added, " flush=", ferr, " out=", out_pck)
	quit(0)

func _collect_files(root: String, rel_dir: String, out: Array[String]) -> void:
	var dir_path := root
	if rel_dir != "":
		dir_path = root + "/" + rel_dir
	var d := DirAccess.open(dir_path)
	if d == null:
		return
	d.list_dir_begin()
	var name := d.get_next()
	while name != "":
		if name != "." and name != "..":
			var rel := name if rel_dir == "" else rel_dir + "/" + name
			if d.current_is_dir():
				_collect_files(root, rel, out)
			else:
				out.append(rel)
		name = d.get_next()
	d.list_dir_end()
