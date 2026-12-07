Name:           classicgames
Version:        %{classicgames_version}
Release:        %{?classicgames_release}%{!?classicgames_release:ZWIEGNET.1.el10}
Summary:        Original classic desktop games from Zwiegnet
License:        GPL-3.0-or-later
URL:            https://github.com/azwieg103/classicgames
Vendor:         Zwiegnet
Packager:       Zwiegnet
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3
BuildRequires:  python3-pygame
BuildRequires:  dejavu-sans-fonts
Requires:       python3
Requires:       python3-pygame
Requires:       dejavu-sans-fonts

%global debug_package %{nil}

%description
Zwiegnet Classic Games is a set of original re-creations: Cadet Pinball,
Minesweeper, Klondike solitaire, Rodent's Revenge, Zwiegnet Reading
Adventures: Oz, and Westward Trail. The reading game is also available as
the oz command. Art and text are original. Python and pygame are required
from the system, including EPEL on Enterprise Linux 10.

%prep
%setup -q -n classicgames

%build
# Interpreted Python. Nothing to compile.

%check
export SDL_VIDEODRIVER=dummy
export SDL_AUDIODRIVER=dummy
export PYTHONPATH=$PWD/src
python3 -m unittest discover -s tests -v

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_datadir}/classicgames
cp -a src/classicgames %{buildroot}%{_datadir}/classicgames/
find %{buildroot} -type d -name __pycache__ -exec rm -rf {} +
mkdir -p %{buildroot}%{_bindir}
install -m 0755 packaging/linux/classicgames %{buildroot}%{_bindir}/classicgames
for game in minesweeper solitaire pinball rodent oz westward; do
  ln -sf classicgames %{buildroot}%{_bindir}/$game
done
mkdir -p %{buildroot}%{_mandir}/man6
install -m 0644 man/classicgames.6 %{buildroot}%{_mandir}/man6/classicgames.6
install -m 0644 man/oz.6 %{buildroot}%{_mandir}/man6/oz.6
mkdir -p %{buildroot}%{_datadir}/applications
install -m 0644 packaging/linux/applications/*.desktop %{buildroot}%{_datadir}/applications/
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/256x256/apps
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps
install -m 0644 assets/icons/*.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/
install -m 0644 assets/zwiegnet/zwiegnet-mark.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/classicgames.svg

%files
%license LICENSE
%doc README.md
%{_bindir}/classicgames
%{_bindir}/minesweeper
%{_bindir}/solitaire
%{_bindir}/pinball
%{_bindir}/rodent
%{_bindir}/oz
%{_bindir}/westward
%{_datadir}/classicgames/classicgames
%{_mandir}/man6/classicgames.6*
%{_mandir}/man6/oz.6*
%{_datadir}/applications/classicgames.desktop
%{_datadir}/applications/minesweeper.desktop
%{_datadir}/applications/solitaire.desktop
%{_datadir}/applications/pinball.desktop
%{_datadir}/applications/rodent.desktop
%{_datadir}/applications/oz.desktop
%{_datadir}/applications/westward.desktop
%{_datadir}/icons/hicolor/256x256/apps/*.png
%{_datadir}/icons/hicolor/scalable/apps/classicgames.svg

%changelog
* Mon Dec 07 2026 Zwiegnet <https://zwiegnet.com> - 1.6.0-ZWIEGNET.1.el10
- Cadet Pinball cabinet art. The ball stays in the playfield.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.5.0-ZWIEGNET.1.el10
- Minesweeper pixel face, flag, and mine, with press-to-reveal tiles.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.4.0-ZWIEGNET.1.el10
- Solitaire court cards, and the Rodent hint fully on screen.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.3.0-ZWIEGNET.1.el10
- Illustrated Oz chapters and a 50-level Rodent's Revenge pantry.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.2.1-ZWIEGNET.1.el10
- Working menus, Minesweeper face button, and pinball launch containment.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.2.0-ZWIEGNET.1.el10
- Separate desktop launchers and saved settings for each game.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.1.0-ZWIEGNET.1.el10
- Closer classic layouts, colors, and original high-fidelity art for all six games.
* Fri Dec 04 2026 Zwiegnet <https://zwiegnet.com> - 1.0.0-ZWIEGNET.1.el10
- Initial Zwiegnet release of the six classic games.
