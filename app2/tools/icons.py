import cairocffi as cairo, math
def icon(size, path, pad=0.0, round_=True):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,size,size); c=cairo.Context(s)
    r=size*0.22 if round_ else 0
    c.new_path()
    if r:
        c.arc(size-r,r,r,-math.pi/2,0); c.arc(size-r,size-r,r,0,math.pi/2); c.arc(r,size-r,r,math.pi/2,math.pi); c.arc(r,r,r,math.pi,1.5*math.pi)
    else: c.rectangle(0,0,size,size)
    g=cairo.RadialGradient(size*.75,-size*.05,0,size*.75,-size*.05,size*.95)
    g.add_color_stop_rgba(0,0.886,0.714,0.361,0.20); g.add_color_stop_rgba(1,0.886,0.714,0.361,0)
    c.set_source_rgb(0.071,0.078,0.110); c.fill_preserve(); c.set_source(g); c.fill()
    k=size*(1-2*pad)/512; o=size*pad
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(0.702,0.690,0.969,0.95); c.set_line_width(14*k); c.arc(o+256*k,o+256*k,118*k,0,2*math.pi); c.stroke()
    c.set_source_rgb(0.949,0.929,0.890); c.set_line_width(26*k); c.move_to(o+256*k,o+96*k); c.line_to(o+256*k,o+416*k); c.stroke()
    c.set_source_rgb(0.886,0.714,0.361); c.arc(o+256*k,o+256*k,46*k,0,2*math.pi); c.fill()
    s.write_to_png(path)
icon(512,'public/icons/icon-512.png'); icon(192,'public/icons/icon-192.png')
icon(512,'public/icons/maskable-512.png',pad=0.12,round_=False); icon(180,'public/icons/apple-touch-icon.png',round_=False)
icon(32,'public/icons/favicon-32.png')
