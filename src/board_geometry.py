"""Shared millimetre geometry for the paper storage box and playable grids."""
CELL = 43
PIECE = 40
COLS, ROWS = 3, 4
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
FOLDED = (WIDTH, HEIGHT // 2)
ART_SCALE = CELL / 48  # Scale the existing themed artwork from its original grid.


def begin_compact_art(canvas, x=105, y=135):
    """Scale legacy artwork around the centre of its playing grid."""
    canvas.saveState()
    canvas.translate(x, y)
    canvas.scale(ART_SCALE, ART_SCALE)
    canvas.translate(-x, -y)


def cut_fold_guides(canvas, x=105, y=135):
    """Draw the trim rectangle and two external fold marks in mm coordinates."""
    canvas.saveState()
    canvas.setStrokeColorRGB(.14, .21, .20)
    canvas.setLineWidth(.6)
    left, bottom = x - WIDTH / 2, y - HEIGHT / 2
    canvas.rect(left, bottom, WIDTH, HEIGHT, fill=0, stroke=1)
    canvas.setLineWidth(.35)
    canvas.setDash(1.25, .9)
    canvas.line(left - 8, y, left - 1, y)
    canvas.line(left + WIDTH + 1, y, left + WIDTH + 8, y)
    canvas.restoreState()
