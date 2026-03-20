from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'galileo_teleop_gui'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sergiolopezcb',
    maintainer_email='sergio.lopez.carballo@alumnos.upm.es',
    description='GUI for teleoperating the Galileo robot',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'teleop_gui = galileo_teleop_gui.main:main',
        ],
    },
)
