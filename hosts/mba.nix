{ config, pkgs, ... }:
{
  # List packages installed in system profile. To search by name, run:
  # $ nix-env -qaP | grep wget
  environment.systemPackages = [
    pkgs.vim
    pkgs.neovim # Text Editor
    pkgs.tldr # Command cheatsheet
    pkgs.tmux # Session manager
    pkgs.nixfmt # The .nix files formatter

    pkgs.darwin.trash
    pkgs.iina
    pkgs.pngpaste
  ];

  # Envionrment variables
  environment.variables = {
    EDITOR = "nvim";
    HOMEBREW_CORE_GIT_REMOTE = "https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git";
    HOMEBREW_BREW_GIT_REMOTE = "https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/brew.git";
  };

  services = {
    # PostgreSQL
    postgresql = {
      enable = true;
      package = pkgs.postgresql_18;
      dataDir = "/var/lib/postgresql";
      # FIXME: We still need to create database manually.
      initdbArgs = [ "--username=martinlwx" ];
    };
  };

  # WARN: We need to install homebrew manually though.
  homebrew = {
    # enable nix-darwin to manage installing/updating/upgrading Homebrew taps, formulae, casks, etc.
    enable = true;
    casks = [
      "baidunetdisk"
      "ghostty"
      "netnewswire"
      "raindropio"
      "wechat"
      "betterdisplay"
      "google-chrome"
      "obsidian"
      "tinycast"
      "calibre"
      "hammerspoon"
      "orbstack"
      "teamviewer"
      "font-lxgw-wenkai"
      "stats"
    ];
  };

  # WARN: As the time of writing, the initialScript, ensureDatabases, or ensureUsers
  #       are still unavailable.
  # workaround: https://github.com/nix-darwin/nix-darwin/issues/339
  system.activationScripts.preActivation = {
    # Generate this file!
    enable = true;
    # The file content
    text = ''
      if [ ! -d "/var/lib/postgresql" ]; then
        echo "creating PostgreSQL data directory..."
        sudo mkdir -m 750 -p /var/lib/postgresql
        chown -R martinlwx:staff /var/lib/postgresql
      fi
    '';
  };

  # Necessary for using flakes on this system.
  nix.settings.experimental-features = "nix-command flakes";

  # Reclaim disk space periodically in the 0th of the week
  nix.gc = {
    automatic = true;
    interval = {
      Weekday = 0;
      Hour = 0;
      Minute = 0;
    };
    options = "--delete-older-than 30d";
  };
  # Use hardlinks for identical artifacts
  nix.settings.auto-optimise-store = true;

  # Used for backwards compatibility, please read the changelog before changing.
  # $ darwin-rebuild changelog
  system.stateVersion = 6;

  # The platform the configuration will be used on.
  nixpkgs.hostPlatform = "aarch64-darwin";

  # Enable Touch ID and Apple Watch with sudo.
  security.pam.services.sudo_local.touchIdAuth = true;

  # macOS system settings
  system.primaryUser = "martinlwx";
  system.defaults = {
    # Menu bar settings.
    controlcenter = {
      BatteryShowPercentage = false;
    };
    # Dock settings.
    dock = {
      autohide = false;
    };
    # Finder settings.
    finder = {
      AppleShowAllExtensions = true;
      FXPreferredViewStyle = "clmv"; # Column View
    };
    NSGlobalDomain = {
      # Do not automatically switch between light and dark mode
      AppleInterfaceStyleSwitchesAutomatically = false;
      # # Narrow the space between status icons in the menu bar
      # NSStatusItemSpacing = 8;
    };
    screencapture.location = "~/Documents/images";
  };
}
