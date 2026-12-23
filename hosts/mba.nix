{ pkgs, ... }:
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
    CustomUserPreferences = {
      NSGlobalDomain = {
        # Do not use the Caps Lock key to switch to and from ABC
        TISRomanSwitchState = 0;
      };
    };
  };

  # Remap Caps Lock to Right Control so Rime handles Chinese/English switching
  # without triggering macOS Caps Lock state or the blue indicator bubble.
  system.keyboard = {
    enableKeyMapping = true;
    userKeyMapping = [
      {
        HIDKeyboardModifierMappingSrc = 30064771129; # 0x700000039 (Caps Lock)
        HIDKeyboardModifierMappingDst = 30064771300; # 0x7000000E4 (Right Control)
      }
    ];
  };

  # Disable "Select the previous input source" (Ctrl + Space, hotkey 60) via
  # -dict-add so other entries in AppleSymbolicHotKeys are preserved, avoiding
  # accidental input source switching when fast-typing CapsLock (Control_R) + Space.
  # parameters: [32 (ASCII Space), 49 (keyCode Space), 262144 (0x40000 = Control)]
  system.activationScripts.postActivation.text = ''
    launchctl asuser "$(id -u -- martinlwx)" sudo --user=martinlwx -- \
      defaults write com.apple.symbolichotkeys AppleSymbolicHotKeys -dict-add 60 '
        <dict>
          <key>enabled</key>
          <false/>
          <key>value</key>
          <dict>
            <key>parameters</key>
            <array>
              <integer>32</integer>
              <integer>49</integer>
              <integer>262144</integer>
            </array>
            <key>type</key>
            <string>standard</string>
          </dict>
        </dict>
      '
    launchctl asuser "$(id -u -- martinlwx)" sudo --user=martinlwx -- \
      /System/Library/PrivateFrameworks/SystemAdministration.framework/Resources/activateSettings -u
  '';
}
