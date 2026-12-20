vim.pack.add({
	{ src = "https://github.com/nvim-mini/mini.icons", name = "mini.icons" },
})
local MiniIcons = require("mini.icons")
MiniIcons.setup()
MiniIcons.mock_nvim_web_devicons()
