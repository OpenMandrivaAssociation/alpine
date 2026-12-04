# Regenerating configure.ac with current autoconf leaves STDC_HEADERS
# unset and defines mode_t as int. The script in the tarball is correct.
%define _disable_rebuild_configure 1

Summary: Command line email client
Name: alpine
Version: 2.26
Release: 3
License: Apache License
Group: Networking/Mail
Source: https://alpineapp.email/alpine/release/src/alpine-%{version}.tar.xz
Patch0: https://alpineapp.email/alpine/patches/alpine-%{version}/all.patch.gz
Patch1: alpine-2.00-link.patch
Patch2: alpine-2.26-no-Lusrlib.patch
# ASN1_IA5STRING is opaque in OpenSSL 4.
Patch3: alpine-2.26-openssl4-ia5.patch
# ASN1_INTEGER is opaque in OpenSSL 4.
Patch4: alpine-2.26-openssl4-serial.patch
URL: https://alpineapp.email/
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool-base
BuildRequires:	slibtool
BuildRequires:	make
BuildRequires: aspell
BuildRequires: pkgconfig(ncurses)
BuildRequires: pam-devel
BuildRequires: pkgconfig(openssl)
BuildRequires: pkgconfig(ldap)
BuildRequires: gettext-devel
Conflicts: pine
Requires: aspell
Requires: mailcap

%description
Alpine is a tool for reading, sending, and managing e-mail and 
internet news (usenet) messages. It is the successor to Pine and 
was developed by Computing & Communications at the University of
Washington.

Though originally designed for inexperienced email users,
Alpine supports many advanced features and a large number of
configuration and personal-preference options.

This package contains re-alpine, a continuation of alpine. It is
patched to add support for maildir style mailboxes.

%prep
%autosetup -p1 -n %{name}-%{version}
touch imap/ip6
# -L/usr/lib selects the 32-bit ncurses, so the terminfo probe fails.
sed -i \
	-e 's|LDFLAGS="-L$alpine_SSLLIB $LDFLAGS"|:|' \
	-e 's|LDFLAGS="-L${alpine_SSLDIR}/lib $LDFLAGS"|:|' \
	configure
%configure --without-krb5 \
           --without-tcl \
           --with-c-client-target=lfd \
           --with-passfile=.alpine.passfile \
           --with-system-pinerc=%{_sysconfdir}/pine.conf \
           --with-system-fixed-pinerc=%{_sysconfdir}/pine.conf.fixed
# Clang rejects the implicit int in the qsort probe, so the shipped
# script records the compare argument type as char.
sed -i 's/^#define qsort_t char$/#define qsort_t void/' include/config.h

%build
# The bundled c-client rules write OSTYPE in one directory and read it
# from another. Parallel make loses that file.
%make_build -j1

%install
%make_install

# create/touch %ghost'd files
mkdir -p %{buildroot}%{_sysconfdir}
touch %{buildroot}%{_sysconfdir}/pine.conf
touch %{buildroot}%{_sysconfdir}/pine.conf.fixed

%files
%doc README LICENSE
%{_bindir}/alpine
%{_bindir}/pico
%{_bindir}/pilot
%{_bindir}/rpload
%{_bindir}/rpdump
%{_mandir}/man1/alpine.1*
%{_mandir}/man1/pico.1*
%{_mandir}/man1/pilot.1*
%{_mandir}/man1/rpload.1*
%{_mandir}/man1/rpdump.1*
%ghost %config(noreplace) %{_sysconfdir}/pine.conf
%ghost %config(noreplace) %{_sysconfdir}/pine.conf.fixed
