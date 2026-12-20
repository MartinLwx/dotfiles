-- Enable Lua bytecode cache for faster startup
vim.loader.enable()

-- Disable unused built-in plugins (mini.files replaces netrw)
vim.g.loaded_netrw = 1
vim.g.loaded_netrwPlugin = 1
vim.g.loaded_tutor_mode_plugin = 1
vim.g.loaded_2html_plugin = 1
vim.g.loaded_tohtml = 1

-- Hint: use `:h <option>` to figure out the meaning if needed
vim.opt.clipboard = "unnamedplus" -- use system clipboard
vim.opt.completeopt = { "menu", "menuone", "noselect" }
vim.opt.mouse = "a" -- allow the mouse to be used in Nvim
vim.opt.scrolloff = 10 -- no less than 10 lines even if you keep scrolling down
vim.opt.swapfile = false -- no .swp file
vim.opt.shada = "'50,<50,s10,h,r/tmp/,r/private/" -- cap shada size (skip ! globals and /tmp marks)

-- Indentation
vim.api.nvim_create_autocmd("FileType", {
	pattern = { "python", "lua" },
	callback = function()
		vim.opt_local.tabstop = 4 -- the number of visual spaces per TAB
		vim.opt_local.softtabstop = 4 -- number of spaces in tab when editing
		vim.opt_local.shiftwidth = 4 -- insert 4 spaces on a tab
		vim.opt_local.expandtab = true -- tabs are spaces, mainly because of Python
	end,
})
vim.api.nvim_create_autocmd("FileType", {
	pattern = { "c", "cpp", "ocaml" },
	callback = function()
		vim.opt_local.tabstop = 2 -- the number of visual spaces per TAB
		vim.opt_local.softtabstop = 2 -- number of spaces in tab when editing
		vim.opt_local.shiftwidth = 2 -- insert 2 spaces on a tab
		vim.opt_local.expandtab = true -- tabs are spaces, mainly because of python
	end,
})

-- UI config
vim.opt.number = true -- show absolute number
vim.opt.relativenumber = true -- Show relative line number
vim.opt.signcolumn = "yes:1" -- Always reserve one cell, so signs appearing/disappearing never shift the text
vim.opt.cursorline = true -- highlight cursor line underneath the cursor horizontally
vim.opt.splitbelow = true -- open new vertical split bottom
vim.opt.splitright = true -- open new horizontal splits right
vim.opt.termguicolors = true -- enable 24-bit RGB color in the TUI
vim.opt.showmode = false -- we are experienced, and we don't need the "-- INSERT --" mode hint
vim.opt.winborder = "rounded" -- add rounded border for floating window

-- Searching
vim.opt.incsearch = true -- search as characters are entered
vim.opt.hlsearch = false -- do not highlight matches
vim.opt.ignorecase = true -- ignore case in searches by default
vim.opt.smartcase = true -- but make it case sensitive if an uppercase is entered
