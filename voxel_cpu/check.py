from studio import story, frame
assert len(story(0)) == 8 and story(1)!=story(0)
for i in range(8):
    a=frame(i*4+2,270,story(0))
    assert a.size==(270,480) and a.tobytes()==frame(i*4+2,270,story(0)).tobytes()
print("8 planos determinísticos OK")
