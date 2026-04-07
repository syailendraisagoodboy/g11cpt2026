
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
import sys
# code models how heat conducts on a 2d surface
#input
def get_input():
    try:
        size = int(input("Enter the size of the grid: "))
    except ValueError:
        print("Invalid.")
        return get_input()
    if not (3 < size < 31):
        print("Size must be between 4 and 30.")
        return get_input()

    fixed = {}
#loop breaks if x is selected which continues the code
    building = True
    while building:
        choice = input("[P] to place a coordinate, [X] to start: ").upper()
        if choice == 'X':
            if len(fixed) < 1:
                print("Please place a coordinate first.")
                continue
            building = False
        elif choice == 'P':
            try:
                r = int(input('Row: '))
                if not (0 <= r < size):
                    print(f"Row must be between 0 and {size-1}.")
                    continue
                c = int(input('Column: '))
                if not (0 <= c < size):
                    print(f"Column must be between 0 and {size-1}.")
                    continue
                t = float(input('Temperature (C*): '))
                if t < -273:
                    print("Temperature cannot go below -273 C (absolute zero).")
                    continue
            except ValueError:
                print('Invalid,')
                continue


            fixed[(r, c)] = t #stores temperature into coordinate

    return size, fixed


size, fixed = get_input()
default = 20.0
#2d array
grid = [] #list of values in the grid
for r in range(size): #x dimension first
    row = []
    for c in range (size): #second dimension
        if (r,c) in fixed:
            row.append(fixed[(r,c)])
        else:
            row.append(default) #if not it becomes the default (20.0)
    grid.append(row) #appends every row into the main grid after checking the coordinates

#adapts to the grid size
steps_per_frame = max(1, size // 6)

def diffuse(grid, fixed, cooling = 0.04):
    size = len(grid)
    new_grid = [row[:] for row in grid] #new_grid makes copies of the grid that will be altered by a function later
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for r in range(size):
        for c in range (size):
            if (r, c) in fixed:
                continue    #this whole thing checks if a coordinate is in the fixed point dictionary or not to run next

            total = 0.0 #get value of neighbouring column and row of fixed point
            count = 0
            for dr, dc in directions:
                nr, nc = r + dr, c +dc
                if 0 <= nr < size and 0 <= nc < size:
                    total += grid[nr][nc]
                    count += 1
 
            new_grid[r][c] = max(total / count - cooling, -273) # calculates the average of the neighbours which mimics conduction

    return new_grid #returns the new grid

#visualization
plt.rcParams['toolbar'] = 'None'
fig = plt.figure(figsize=(12, 6))
# [left, bottom, width, height]
ax_left  = fig.add_axes([0.05, 0.15, 0.40, 0.75])
ax_right = fig.add_axes([0.52, 0.15, 0.35, 0.75])
ax_cbar  = fig.add_axes([0.88, 0.15, 0.02, 0.75])

v_min = min(list(fixed.values()) + [default])
v_max = max(list(fixed.values()) + [default])

img = ax_right.imshow(grid, cmap="magma", interpolation='nearest', vmin=v_min, vmax=v_max)
fig.colorbar(img, cax=ax_cbar, label='Temperature')
#                  x     y
fig.text(0.25, 0.92, 'Preview', ha='center', fontsize=12)
fig.text(0.695, 0.92, f'Heatmap ({size}x{size})', ha='center', fontsize=12)

# grid lines on heatmap
ax_right.set_xticks([i - 0.5 for i in range(size + 1)], minor=True)
ax_right.set_yticks([i - 0.5 for i in range(size + 1)], minor=True)
ax_right.grid(which='minor', color='#555555', linestyle='-', linewidth=0.5)
ax_right.tick_params(which='both', bottom=False, left=False, labelbottom=False, labelleft=False)

# H/C labels on fixed points
for (r, c), val in fixed.items():
    if val > default:
        char, col = 'H', '#FFCC00'
    else:
        char, col = 'C', '#00FFFF'
    ax_right.text(c, r, char, color=col, ha='center', va='center', fontweight='bold', fontsize=10)

ax_left.axis('off')

def draw(ax, grid, size, fixed):
    ax.clear()
    ax.axis('off')
    for r in range(size):
        for c in range(size):
            label = f"{grid[r][c]:.1f}"
            if (r, c) in fixed:
                label += "*"
            ax.text(c, r, label, ha="center", va="center", fontsize=7)
    ax.set_xlim(-0.5, size - 0.5)
    ax.set_ylim(size - 0.5, -0.5)

def update(frame):
    global grid
    for _ in range(steps_per_frame):
        grid = diffuse(grid, fixed)
    draw(ax_left, grid, size, fixed)
    img.set_data(grid)
    return [img]

#close butt

ax_close = plt.axes([0.45, 0.03, 0.2, 0.05])
btn_close = Button(ax_close, 'CLOSE', color='#333333', hovercolor='#552222')
btn_close.label.set_color('white')

def close_sim(event):
    plt.close()
    sys.exit()
btn_close.on_clicked(close_sim)

#calls update window from figure every interval in ms
ani = FuncAnimation(fig, update, interval=50)
plt.show()