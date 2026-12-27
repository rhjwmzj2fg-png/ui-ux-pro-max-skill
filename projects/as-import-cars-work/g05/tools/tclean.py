own = {b.name for b in s.ob.values()}; ext_ = [b for b in list(s.coll.objects) if b.name not in own]
print('лишние', [b.name for b in ext_])
for b in ext_: me = b.data; bpy.data.objects.remove(b); bpy.data.meshes.remove(me)
out = 'ok'
