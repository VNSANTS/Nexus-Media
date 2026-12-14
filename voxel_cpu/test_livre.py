from livre import parse,frame
a=parse("Lia correu pela floresta. Ela ergueu a lanterna. Na caverna, a porta se abriu.")
assert len(a)==3 and a[0]["run"] and a[1]["place"]=="mata" and a[1]["lift"] and a[2]["open"]
assert parse("Lia saltou no deserto!")[0]["jump"]
for s in a: assert frame(s,.5,270).size==(270,480)
