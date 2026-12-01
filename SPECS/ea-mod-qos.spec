%global ns_name ea-apache24
%global upstream_name mod_qos
%global nice_name mod-qos

%if 0%{?rhel} >= 10
# https://docs.fedoraproject.org/en-US/packaging-guidelines/#_brp_buildroot_policy_scripts
%global __brp_check_rpaths %{nil}
%endif

Name: %{ns_name}-%{nice_name}
Version: 11.81
Summary: mod_qos is a quality of service module for the Apache Web Server.

# Doing release_prefix this way for Release allows for OBS-proof versioning, See EA-4556 for more details
%define release_prefix 1
License: Apache License, Version 2.0
Release: %{release_prefix}%{?dist}.cpanel
Group: System Environment/Daemons
Vendor: cPanel, Inc.
URL: https://sourceforge.net/projects/mod-qos/
Source: mod-qos-%{version}.tar.gz
Source1: 100_mod_qos.conf
Source2: qos.conf

BuildRoot: %{_tmppath}/%{name}-%{version}-%{release}-root-%(%{__id_u} -n)

%if 0%{?rhel} >= 10
BuildRequires: pcre2-devel
Requires: pcre2
%else
BuildRequires: pcre-devel
Requires: pcre
%endif

BuildRequires: tree
BuildRequires: ea-apache24-devel ea-apr-devel ea-apr-util-devel
Requires: ea-apr ea-apr-util
Requires: ea-apache24

# This only works with worker, and worker has the right logic to conflict
# with any other mpm
Requires: ea-apache24-mod_mpm_worker

%define apr_lib /opt/cpanel/ea-apr16/lib64
%define apr_include /opt/cpanel/ea-apr16/include

%if 0%{?rhel} > 7
BuildRequires: openssl, openssl-devel
Requires: openssl
%else
BuildRequires: ea-openssl11 >= %{ea_openssl_ver}, ea-openssl11-devel >= %{ea_openssl_ver}
Requires: ea-openssl11 >= %{ea_openssl_ver}
%endif

%description
mod_qos is a quality of service module for the Apache Web Server. It
implements control mechanisms that can provide different priority to different
requests and controls server access based on available resources

%prep
%setup -q -n mod_qos-%{version}

cp %{SOURCE1} .
cp %{SOURCE2} .

%build
cd apache2
%define apr_lib /opt/cpanel/ea-apr16/lib64
%if 0%{?rhel} > 7
%if 0%{?rhel} >= 10
    %{_httpd_apxs} -L/usr/lib64 -L%{apr_lib} -c mod_qos.c -lcrypto -lpcre2-posix -lapr-1 -laprutil-1
%else
    %{_httpd_apxs} -L/usr/lib64 -L%{apr_lib} -c mod_qos.c -lcrypto -lpcre -lapr-1 -laprutil-1
%endif
%else
    # NOTE: this is for CentOS_7 only

    # OK this is doing quadruple back flips and well I cannot get this done otherwise
    # the normal task is to call apxs, but I could not coerce it to use the rpath I needed
    # so my first choice was to do the outputted libtool commands, but I still could not
    # coerce the rpath.
    #
    # So the final step was to use libtool to compile the code
    # and use the libtool outputted gcc command to link it and then coercing the rpath as
    # we need it.
    #

    mkdir -p .libs
    /opt/cpanel/ea-apr16/lib64/apr-1/build/libtool --verbose --mode=compile gcc -std=gnu99 -prefer-pic -O2 -g -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector-strong --param=ssp-buffer-size=4 -grecord-gcc-switches -m64 -mtune=generic  -DLINUX -D_REENTRANT -D_GNU_SOURCE -pthread -I/usr/include/apache2  -I/opt/cpanel/ea-apr16/include/apr-1   -I/opt/cpanel/ea-apr16/include/apr-1 -I/opt/cpanel/ea-openssl11/include  -c -o mod_qos.lo mod_qos.c && touch mod_qos.slo
    gcc -shared  -fPIC -DPIC .libs/mod_qos.o -Wl,-rpath="/opt/cpanel/ea-openssl11/lib:/opt/cpanel/ea-apr16/lib64:/opt/cpanel/ea-apr16/lib64" -L/usr/lib64 -L/opt/cpanel/ea-openssl11/lib -L/opt/cpanel/ea-apr16/lib64 -lcrypto -lpcre /opt/cpanel/ea-apr16/lib64/libaprutil-1.so -lcrypt -lexpat -ldb-5.3 /opt/cpanel/ea-apr16/lib64/libapr-1.so -lpthread -ldl  -Wl,-z -Wl,relro -Wl,-z -Wl,now   -pthread -Wl,-soname -o .libs/mod_qos.so
%endif
mv .libs/%{upstream_name}.so .
strip -g %{upstream_name}.so

%install
set -x
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_httpd_moddir}
mkdir -p %{buildroot}%{_sysconfdir}/apache2/conf.modules.d/
mkdir -p %{buildroot}%{_sysconfdir}/apache2/conf.d/

install apache2/%{upstream_name}.so %{buildroot}%{_httpd_moddir}/
install -m 0644 -p 100_mod_qos.conf %{buildroot}%{_sysconfdir}/apache2/conf.modules.d/100_mod_qos.conf
install -m 0644 -p qos.conf %{buildroot}%{_sysconfdir}/apache2/conf.d/qos.conf

%clean
rm -rf %{buildroot}

%files
%{_libdir}/apache2/modules/mod_qos.so
%config(noreplace) %{_sysconfdir}/apache2/conf.modules.d/100_mod_qos.conf
%config(noreplace) %{_sysconfdir}/apache2/conf.d/qos.conf

%changelog
* Tue Dec 01 2026 Cory McIntire <cory.mcintire@webpros.com> - 11.81-1
- EA-13679: Update ea-apache24-mod-qos from v11.80 to v11.81

* Tue Nov 24 2026 EA4 Update Bot <cory.mcintire@webpros.com> - 11.80-1
- EA-13675: Update ea-apache24-mod-qos from v11.79 to v11.80

* Sat Jun 06 2026 EA4 Update Bot <cory.mcintire@webpros.com> - 11.79-1
- EA-13457: Update ea-apache24-mod-qos from v11.78 to v11.79

* Fri Apr 24 2026 Heekyoung Park <heekyoung.park@webpros.com> - 11.78-2
- EA4-260: Build for Ubuntu 26.04

* Tue Feb 17 2026 Cory McIntire <cory.mcintire@webpros.com> - 11.78-1
- EA-13348: Update ea-apache24-mod-qos from v11.77 to v11.78

* Tue Feb 10 2026 Cory McIntire <cory.mcintire@webpros.com> - 11.77-1
- EA-13337: Update ea-apache24-mod-qos from v11.76 to v11.77

* Fri Jan 03 2025 Cory McIntire <cory@cpanel.net> - 11.76-1
- EA-12623: Update ea-apache24-mod-qos from v11.75 to v11.76

* Fri Apr 19 2024 Cory McIntire <cory@cpanel.net> - 11.75-1
- EA-12101: Update ea-apache24-mod-qos from v11.74 to v11.75

* Mon May 22 2023 Cory McIntire <cory@cpanel.net> - 11.74-1
- EA-11430: Update ea-apache24-mod-qos from v11.73 to v11.74

* Wed May 17 2023 Dan Muey <dan@cpanel.net> - 11.73-2
- ZC-10938: Remove DISABLE_DEBUGINFO (and i586 if any) from Makefile, deal w/ debug_package nil

* Mon Jan 09 2023 Travis Holloway <t.holloway@cpanel.net> - 11.73-1
- EA-11147: Update ea-apache24-mod-qos from v11.72 to v11.73

* Mon May 16 2022 Cory McIntire <cory@cpanel.net> - 11.72-1
- EA-10709: Update ea-apache24-mod-qos from v11.71 to v11.72

* Fri Mar 11 2022 Julian Brown <julian.brown@cpanel.net> - 11.71-1
- ZC-9726: Initial build

