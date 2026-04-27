Name:           shadow
Version:        4.18.0
Release:        2%{?dist}
Summary:        Shadow password file and account management tools
Summary(ru):    Программы для управления учетными записями пользователей и групп

License:        BSD-3-Clause AND GPL-2.0-or-later
URL:            https://github.com/shadow-maint/shadow
Source0:        https://github.com/shadow-maint/shadow/releases/download/%{version}/%{name}-%{version}.tar.xz

Source1:        login
Source2:        passwd
Source3:        su
Source4:        chpasswd
Source5:        chage
Source6:        sshd
Source12:       useradd

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  cracklib-devel
BuildRequires:  Linux-PAM-devel
BuildRequires:  libpwquality-devel

Requires:       cracklib
Requires:       Linux-PAM
Requires:       libpwquality
Requires:       openssl
Requires:       %{name}-libs = %{version}-%{release}
Requires:       %{name}-tools = %{version}-%{release}

Provides:       shadow-utils

%description
Shadow is a suite of tools for managing local user and group accounts on
Unix-like systems. It provides utilities such as useradd/usermod/userdel and
groupadd/groupmod/groupdel, and maintains secure password storage using the
shadow password file (/etc/shadow).

%description -l ru
Shadow — это набор утилит для управления локальными учетными записями
пользователей и групп в Unix-подобных системах. Он включает инструменты
useradd/usermod/userdel и groupadd/groupmod/groupdel, а также обеспечивает
безопасное хранение паролей с помощью теневого файла /etc/shadow.

%package        tools
Summary:        Tools for managing user and group accounts
Summary(ru):    Инструменты для управления учетными записями пользователей и групп
Requires:       %{name}-libs = %{version}-%{release}
Requires:       %{name} = %{version}-%{release}
Conflicts:      toybox < 0.8.2-2

%description tools
This subpackage contains account and password management tools such as chage,
chfn, chsh, expiry, faillog, gpasswd, lastlog, newgrp, nologin, passwd, sg,
su and vipw.

%description -l ru tools
Этот подпакет содержит утилиты для управления учетными записями и паролями,
включая chage, chfn, chsh, expiry, faillog, gpasswd, lastlog, newgrp, nologin,
passwd, sg, su и vipw.

%package        libs
Summary:        Libraries for managing user and group accounts
Summary(ru):    Библиотеки для управления учетными записями пользователей и групп

%description libs
This subpackage contains shared libraries provided by shadow (including
libsubid).

%description -l ru libs
Этот подпакет содержит разделяемые библиотеки shadow (включая libsubid).

%package        devel
Summary:        Development files for the shadow package
Summary(ru):    Файлы разработки для пакета shadow
Requires:       %{name} = %{version}-%{release}

%description devel
This subpackage contains header files and the linker symlink needed to build
software using the shadow libraries.

%description -l ru devel
Этот подпакет содержит заголовочные файлы и ссылку для линковщика, необходимые
для сборки ПО, использующего библиотеки shadow.

%prep
%autosetup -p1 -n %{name}-%{version}

sed -i 's/groups$(EXEEXT) //' src/Makefile.in && \
find man -name Makefile.in -exec sed -i 's/groups\.1 / /'   {} \; && \
find man -name Makefile.in -exec sed -i 's/getspnam\.3 / /' {} \; && \
find man -name Makefile.in -exec sed -i 's/passwd\.5 / /'   {} \; && \
sed -e 's@#ENCRYPT_METHOD DES@ENCRYPT_METHOD YESCRYPT@' \
    -e 's@/var/spool/mail@/var/mail@'                   \
    -e '/PATH=/{s@/sbin:@@;s@/bin:@@}'                  \
    -i etc/login.defs

%build
%configure --sysconfdir=/etc  \
           --disable-static   \
           --without-libbsd   \
           --with-{b,yes}crypt \
           --with-selinux     \
           --with-audit
%make_build

%install
%make_install %{?_smp_mflags}

mkdir -p %{buildroot}%{_sysconfdir}/default
cp %{SOURCE12} %{buildroot}%{_sysconfdir}/default
cp etc/{limits,login.access} %{buildroot}%{_sysconfdir}

sed -i 's/USERGROUPS_ENAB.*/USERGROUPS_ENAB no/' %{buildroot}%{_sysconfdir}/login.defs

for FUNCTION in FAIL_DELAY               \
                FAILLOG_ENAB             \
                LASTLOG_ENAB             \
                MAIL_CHECK_ENAB          \
                OBSCURE_CHECKS_ENAB      \
                PORTTIME_CHECKS_ENAB     \
                QUOTAS_ENAB              \
                CONSOLE MOTD_FILE        \
                FTMP_FILE NOLOGINS_FILE  \
                ENV_HZ PASS_MIN_LEN      \
                SU_WHEEL_ONLY            \
                CRACKLIB_DICTPATH        \
                PASS_CHANGE_TRIES        \
                PASS_ALWAYS_WARN         \
                CHFN_AUTH ENCRYPT_METHOD \
                ENVIRON_FILE
do
  sed -i "s/^${FUNCTION}/# &/" %{buildroot}%{_sysconfdir}/login.defs
done

sed -i "s/^PASS_MAX_DAYS.*/PASS_MAX_DAYS    9999/" %{buildroot}%{_sysconfdir}/login.defs

install -vm644 %{SOURCE1} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE2} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE3} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE4} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE5} %{buildroot}%{_sysconfdir}/pam.d/
install -vm644 %{SOURCE6} %{buildroot}%{_sysconfdir}/pam.d/

for PROGRAM in chfn chgpasswd chsh groupadd groupdel \
               groupmems groupmod useradd userdel usermod
do
  install -v -m644 %{buildroot}%{_sysconfdir}/pam.d/chage %{buildroot}%{_sysconfdir}/pam.d/${PROGRAM}
  sed -i "s/chage/$PROGRAM/" %{buildroot}%{_sysconfdir}/pam.d/${PROGRAM}
done

# --- Rootless containers / user namespaces support ---------------------------
# Ensure subordinate id databases exist (Podman rootless, user namespaces).
install -Dpm 0644 /dev/null %{buildroot}%{_sysconfdir}/subuid
install -Dpm 0644 /dev/null %{buildroot}%{_sysconfdir}/subgid

%post
/sbin/ldconfig
%{_sbindir}/pwconv
%{_sbindir}/grpconv

%postun
/sbin/ldconfig

%post libs -p /sbin/ldconfig
%postun libs -p /sbin/ldconfig

%files
%defattr(-,root,root)
%config(noreplace) %{_sysconfdir}/login.defs
%config(noreplace) %{_sysconfdir}/login.access
%attr(0644,root,root) %config(noreplace) %{_sysconfdir}/default/useradd
%config(noreplace) %{_sysconfdir}/limits
%config(noreplace) %{_sysconfdir}/pam.d/*
%config(noreplace) %{_sysconfdir}/subuid
%config(noreplace) %{_sysconfdir}/subgid
%{_bindir}/*
%{_sbindir}/*
%exclude %{_bindir}/su
%exclude %{_bindir}/login
%exclude %{_bindir}/passwd
%{_datadir}/locale/*/LC_MESSAGES/*

%files libs
%defattr(-,root,root)
%{_libdir}/libsubid.so.*

%files tools
%defattr(-,root,root)
%{_bindir}/passwd
%{_bindir}/su
%{_bindir}/login

%files devel
%defattr(-,root,root)
%{_libdir}/libsubid.so
%{_includedir}/%{name}/subid.h

%changelog
* Tue Mar 03 2026 NiceOS Team <niceos@ncsgp.ru> - 4.18.0-2
- Add /etc/subuid and /etc/subgid as %config(noreplace) to support user namespaces
  and stable rootless containers (Podman rootless mode).
- Set default subordinate UID/GID allocation parameters (SUB_UID_*/SUB_GID_*)
  in login.defs for automatic range assignment on user creation.
- Improve out-of-the-box compatibility with container-oriented NiceOS Cloud installations.

- Добавлены файлы /etc/subuid и /etc/subgid как %config(noreplace) для поддержки
  user namespaces и стабильной работы rootless-контейнеров (Podman rootless).
- Заданы параметры SUB_UID_*/SUB_GID_* в login.defs для автоматического
  назначения диапазонов при создании пользователей.
- Улучшена совместимость “из коробки” с контейнерными сценариями NiceOS Cloud.

* Tue Jan 07 2025 NiceOS Team <niceos@ncsgp.ru> - 4.18.0-1
- Initial build for NICE OS
  Первая сборка для НАЙС.ОС
