# Rebuilding the two hand bench posts

Run here in order. The first command regenerates the contract and temporary
geometry in `work/posts/posts.json`. The sheet needs the existing bench and slots.

```sh
python3 -B spec_posts.py
blender -b --factory-startup --python-exit-code 1 --python build_posts.py -- --blocks
blender -b --factory-startup --python-exit-code 1 --python build_posts.py -- --sheet
magick \( work/posts/{left,right,park}.png +append \) \( work/posts/{lock,fork,lift}.png +append \) \( work/posts/{nose,head,crown}.png +append \) \( look.jpg output/spider-sheet.jpg -resize 780x520 -gravity center -background '#232831' -extent 780x520 +append \) -append -resize '1600x1600>' -strip -quality 94 output/posts-sheet.jpg
```

Compare the sheet by eye first. Keep the dark posts, amber cast shoulders,
bright slides, nylon contact faces and visible pin entering the bronze seat.
Then check both builds, including the four deliberately displaced parts.

```sh
blender -b --factory-startup --python-exit-code 1 --python check_posts.py -- --out work/posts --faults
blender -b --factory-startup --python-exit-code 1 --python check_posts.py -- --faults
```

The spec uses bench metres (x, distance from mast, height). Group order drives
the castings in `build_posts.py`. Keep parent pivots and local travel intact.
Use `post()`, `front()` and `run_out()` in the checker as pose examples.
Hide moving chain sections when their top exceeds the specified hide height.
Slide the front post with pin lifted and bar upright at ride. Park it before
turning the bar level. Only the active plug nose turns. Its mate retracts 52 mm.
