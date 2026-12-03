vim.api.nvim_create_autocmd("VimEnter", {
	callback = function()
		if vim.fn.argc() == 0 then
			local git_dir = vim.fn.system("git rev-parse --is-inside-work-tree 2>/dev/null")
			if vim.v.shell_error == 0 and vim.trim(git_dir) == "true" then
				vim.cmd("CodeDiff")
			end
		end
	end,
})
