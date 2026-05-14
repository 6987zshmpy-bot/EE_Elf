<?xml version="1.0" encoding="utf-8"?>
<eagle version="9.6.2">
  <drawing>
    <schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">
      <libraries>
        <library name="nordic">
          <devicesets>
            <deviceset name="NRF54L15">
              <gates>
                <gate name="A" symbol="NRF54L15_SYM" x="0" y="0"/>
              </gates>
              <devices>
                <device name="QFN48" package="QFN48">
                  <connects>
                    <connect gate="A" pin="VDD" pad="1"/>
                    <connect gate="A" pin="GND" pad="2"/>
                  </connects>
                </device>
              </devices>
            </deviceset>
          </devicesets>
        </library>
        <library name="passives">
          <devicesets>
            <deviceset name="CAP">
              <gates>
                <gate name="G$1" symbol="CAP_SYM" x="0" y="0"/>
              </gates>
              <devices>
                <device name="0402" package="0402">
                  <connects>
                    <connect gate="G$1" pin="1" pad="1"/>
                    <connect gate="G$1" pin="2" pad="2"/>
                  </connects>
                </device>
              </devices>
            </deviceset>
          </devicesets>
        </library>
      </libraries>
      <parts>
        <part name="U1" library="nordic" deviceset="NRF54L15" device="QFN48" value="nRF54L15">
          <attribute name="MPN" value="NRF54L15-QFAA-R"/>
          <attribute name="MANUFACTURER" value="Nordic"/>
        </part>
        <part name="C1" library="passives" deviceset="CAP" device="0402" value="100nF"/>
      </parts>
      <sheets>
        <sheet>
          <nets>
            <net name="3V3" class="0">
              <segment>
                <pinref part="U1" gate="A" pin="VDD"/>
                <pinref part="C1" gate="G$1" pin="1"/>
              </segment>
            </net>
            <net name="GND" class="0">
              <segment>
                <pinref part="U1" gate="A" pin="GND"/>
                <pinref part="C1" gate="G$1" pin="2"/>
              </segment>
            </net>
          </nets>
        </sheet>
      </sheets>
    </schematic>
  </drawing>
</eagle>
